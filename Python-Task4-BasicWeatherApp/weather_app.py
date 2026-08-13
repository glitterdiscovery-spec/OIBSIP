import tkinter as tk
import requests
from PIL import Image, ImageTk
import io
import re
import os
from dotenv import load_dotenv

# --- SETUP ---
# Load environment variables from .env file
load_dotenv()
API_KEY = os.getenv("API_KEY")
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast"

# Global state
current_unit = "metric" # 'metric' for Celsius, 'imperial' for Fahrenheit

# Store references to images so they don't get garbage collected
image_references = []

def get_image_from_url(icon_code, size="2x"):
    """Downloads an icon from OpenWeatherMap and returns a PhotoImage."""
    try:
        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@{size}.png"
        icon_response = requests.get(icon_url)
        if icon_response.status_code == 200:
            image_data = icon_response.content
            img = Image.open(io.BytesIO(image_data))
            photo = ImageTk.PhotoImage(img)
            image_references.append(photo)
            return photo
    except Exception:
        pass
    return None

def clear_ui():
    """Clears all weather data and error messages from the screen."""
    error_label.config(text="")
    current_weather_label.config(text="")
    current_icon_label.config(image="")
    current_icon_label.image = None
    
    # clear 6h forecast widgets
    for widget in frame_6h.winfo_children():
        widget.destroy()
        
    # clear 5d forecast widgets
    for widget in frame_5d.winfo_children():
        widget.destroy()

    image_references.clear()

def toggle_units():
    """Switches between Celsius and Fahrenheit."""
    global current_unit
    if current_unit == "metric":
        current_unit = "imperial"
        unit_toggle_btn.config(text="Switch to °C")
    else:
        current_unit = "metric"
        unit_toggle_btn.config(text="Switch to °F")
    
    # If a city is already entered, automatically refresh the data
    if city_entry.get().strip():
        fetch_weather()

def get_temp_string(temp):
    """Returns the temperature formatted with the correct symbol."""
    unit_sym = "°C" if current_unit == "metric" else "°F"
    return f"{round(temp)}{unit_sym}"

def get_speed_string(speed):
    """Returns wind speed formatted with the correct symbol."""
    unit_sym = "m/s" if current_unit == "metric" else "mph"
    return f"{speed} {unit_sym}"

def fetch_weather():
    """Main function to fetch both current weather and the forecast."""
    clear_ui()
    location = city_entry.get().strip()
    
    if not location:
        error_label.config(text="Error: Please enter a city name or ZIP code!")
        return

    # Check if input is a zip code (simple check: starts with a digit)
    is_zip = bool(re.match(r"^\d", location))

    params = {
        "appid": API_KEY,
        "units": current_unit
    }
    
    # API requires different parameters for ZIP code vs City Name
    if is_zip:
        params["zip"] = location
    else:
        params["q"] = location

    try:
        # 1. Fetch current weather
        response = requests.get(BASE_URL, params=params)
        data = response.json()
        
        if str(data.get("cod")) != "200":
            # API returned an error (e.g. city not found)
            error_msg = data.get("message", "Location not found!")
            error_label.config(text=f"Error: {error_msg.capitalize()}")
            return
            
        # Display current weather
        temp = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]
        desc = data["weather"][0]["description"]
        icon_code = data["weather"][0]["icon"]
        
        result_text = (
            f"Temperature: {get_temp_string(temp)}\n"
            f"Condition: {desc.title()}\n"
            f"Humidity: {humidity}%\n"
            f"Wind Speed: {get_speed_string(wind_speed)}"
        )
        current_weather_label.config(text=result_text)
        
        photo = get_image_from_url(icon_code, "4x")
        if photo:
            current_icon_label.config(image=photo)
            current_icon_label.image = photo

        # 2. Fetch Forecast
        fetch_forecast(params)
        
    except requests.exceptions.RequestException:
        error_label.config(text="Error: Could not connect to the internet.")
    except Exception as e:
        error_label.config(text="Error: An unexpected error occurred.")

def fetch_forecast(params):
    """Fetches and displays the 6-hour and 5-day forecasts."""
    try:
        response = requests.get(FORECAST_URL, params=params)
        data = response.json()
        
        if str(data.get("cod")) != "200":
            return # Silent fail for forecast if something goes wrong
            
        forecast_list = data.get("list", [])
        
        # --- 6-Hour Forecast (Next 2 intervals) ---
        tk.Label(frame_6h, text="6-Hour Forecast", font=("Arial", 12, "bold"), bg="#e0e0e0").pack(pady=5)
        forecast_6h_container = tk.Frame(frame_6h, bg="#e0e0e0")
        forecast_6h_container.pack()
        
        for i in range(min(2, len(forecast_list))):
            item = forecast_list[i]
            time_str = item["dt_txt"].split(" ")[1][:5] # Get HH:MM
            temp = item["main"]["temp"]
            icon_code = item["weather"][0]["icon"]
            
            f_frame = tk.Frame(forecast_6h_container, bg="#e0e0e0", padx=10)
            f_frame.pack(side="left")
            
            tk.Label(f_frame, text=time_str, font=("Arial", 10), bg="#e0e0e0").pack()
            photo = get_image_from_url(icon_code, "2x")
            if photo:
                lbl = tk.Label(f_frame, image=photo, bg="#e0e0e0")
                lbl.image = photo
                lbl.pack()
            tk.Label(f_frame, text=get_temp_string(temp), font=("Arial", 10, "bold"), bg="#e0e0e0").pack()

        # --- 5-Day Forecast ---
        tk.Label(frame_5d, text="5-Day Forecast", font=("Arial", 12, "bold"), bg="#e0e0e0").pack(pady=5)
        forecast_5d_container = tk.Frame(frame_5d, bg="#e0e0e0")
        forecast_5d_container.pack()
        
        days_seen = set()
        count = 0
        for item in forecast_list:
            date_str = item["dt_txt"].split(" ")[0]
            time_str = item["dt_txt"].split(" ")[1]
            
            # Grab the forecast around noon (12:00:00) for a consistent daily snapshot
            if date_str not in days_seen and ("12:00:00" in time_str or (count == 0 and len(days_seen) == 0)):
                days_seen.add(date_str)
                count += 1
                
                temp = item["main"]["temp"]
                icon_code = item["weather"][0]["icon"]
                
                # Format date to MM-DD for cleaner display
                display_date = date_str[5:]
                
                f_frame = tk.Frame(forecast_5d_container, bg="#e0e0e0", padx=5)
                f_frame.pack(side="left")
                
                tk.Label(f_frame, text=display_date, font=("Arial", 10), bg="#e0e0e0").pack()
                photo = get_image_from_url(icon_code, "2x")
                if photo:
                    lbl = tk.Label(f_frame, image=photo, bg="#e0e0e0")
                    lbl.image = photo
                    lbl.pack()
                tk.Label(f_frame, text=get_temp_string(temp), font=("Arial", 10, "bold"), bg="#e0e0e0").pack()
                
            if count >= 5:
                break
                
    except Exception as e:
        print("Error fetching forecast:", e)


# --- GUI SETUP ---
window = tk.Tk()
window.title("Advanced Weather App")
window.geometry("500x750")
window.configure(bg="#f0f0f0")

# --- Scrollable Area Setup ---
# Create a canvas and a vertical scrollbar linked to it
main_canvas = tk.Canvas(window, bg="#f0f0f0", highlightthickness=0)
scrollbar = tk.Scrollbar(window, orient="vertical", command=main_canvas.yview)
main_canvas.configure(yscrollcommand=scrollbar.set)

# Pack scrollbar on the right, canvas fills the rest
scrollbar.pack(side="right", fill="y")
main_canvas.pack(side="left", fill="both", expand=True)

# Create a frame inside the canvas to hold all our widgets
scroll_frame = tk.Frame(main_canvas, bg="#f0f0f0")

# Place that frame inside the canvas as a window
canvas_window = main_canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

def on_frame_configure(event):
    """Update scroll region whenever the inner frame changes size."""
    main_canvas.configure(scrollregion=main_canvas.bbox("all"))

def on_canvas_configure(event):
    """Make the inner frame match the canvas width so widgets stretch properly."""
    main_canvas.itemconfig(canvas_window, width=event.width)

scroll_frame.bind("<Configure>", on_frame_configure)
main_canvas.bind("<Configure>", on_canvas_configure)

def on_mousewheel(event):
    """Allow scrolling with the mouse wheel."""
    main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

# Bind mousewheel to the canvas so scrolling works anywhere
main_canvas.bind_all("<MouseWheel>", on_mousewheel)

# --- All widgets go inside scroll_frame now ---

# Title Label
title_label = tk.Label(scroll_frame, text="Advanced Weather App", font=("Arial", 20, "bold"), bg="#f0f0f0")
title_label.pack(pady=10)

# Search Frame
search_frame = tk.Frame(scroll_frame, bg="#f0f0f0")
search_frame.pack(pady=5)

city_entry = tk.Entry(search_frame, font=("Arial", 14), width=20, justify="center")
city_entry.pack(side="left", padx=5)

tk.Label(scroll_frame, text="Enter City Name or ZIP Code (e.g. 10001,US)", font=("Arial", 9), fg="gray", bg="#f0f0f0").pack()

# Buttons Frame
buttons_frame = tk.Frame(scroll_frame, bg="#f0f0f0")
buttons_frame.pack(pady=10)

search_button = tk.Button(buttons_frame, text="Get Weather", font=("Arial", 12, "bold"), command=fetch_weather, bg="#4CAF50", fg="white", width=12)
search_button.pack(side="left", padx=5)

unit_toggle_btn = tk.Button(buttons_frame, text="Switch to °F", font=("Arial", 12), command=toggle_units, width=12)
unit_toggle_btn.pack(side="left", padx=5)

# Error Label (replaces messagebox)
error_label = tk.Label(scroll_frame, text="", font=("Arial", 11, "bold"), fg="red", bg="#f0f0f0")
error_label.pack(pady=5)

# Current Weather Frame
current_frame = tk.Frame(scroll_frame, bg="#ffffff", bd=2, relief="groove")
current_frame.pack(pady=10, padx=20, fill="x")

current_icon_label = tk.Label(current_frame, bg="#ffffff")
current_icon_label.pack(side="left", padx=10)

current_weather_label = tk.Label(current_frame, text="", font=("Arial", 13), bg="#ffffff", justify="left")
current_weather_label.pack(side="left", pady=10, padx=10)

# 6-Hour Forecast Frame
frame_6h = tk.Frame(scroll_frame, bg="#e0e0e0", bd=2, relief="groove")
frame_6h.pack(pady=10, padx=20, fill="x")

# 5-Day Forecast Frame
frame_5d = tk.Frame(scroll_frame, bg="#e0e0e0", bd=2, relief="groove")
frame_5d.pack(pady=10, padx=20, fill="x")

# Start the application
window.mainloop()
