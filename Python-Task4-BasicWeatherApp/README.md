# Advanced Weather App

This is a comprehensive, easy-to-read Python weather application built with a graphical user interface (GUI). It fetches live weather data and forecasts for any city or ZIP code using the OpenWeatherMap API!

## Features
- **🌍 City or ZIP Code Search**: Easily search for weather using either a city name or a ZIP code.
- **🌡️ Live Metrics**: Displays Current Temperature, Humidity, Weather Condition, and Wind Speed.
- **🌤️ Dynamic Weather Icons**: Downloads and displays official OpenWeatherMap icons in the GUI.
- **🕐 6-Hour Forecast**: See what the weather will be like for the next 6 hours.
- **📅 5-Day Forecast**: Get a quick daily overview for the next 5 days.
- **🔄 °C / °F Toggle**: Switch seamlessly between metric (Celsius) and imperial (Fahrenheit) measurements.
- **⚠️ In-GUI Error Handling**: Errors (like "City not found") are displayed cleanly right on the screen, rather than using annoying popups.

## Libraries Used and What They Do:
- **Python**: The main programming language used to build the app.
- **Requests**: Sends requests to the weather API to fetch live data.
- **Tkinter**: Creates the graphical window, buttons, and layouts you see on the screen. (Built into Python).
- **Pillow (PIL)**: Helps us download and display the weather icons/images inside our Tkinter window.
- **OpenWeatherMap API**: The free service providing real-time weather and forecast data.

## Getting Started

1. **Install Requirements:**
   Open your terminal and run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Get an API Key:**
   - Go to [OpenWeatherMap](https://openweathermap.org/) and create a free account.
   - Go to your profile and find your API Key.
   - Open `weather_app.py` in a text editor and paste your API key on line 10 where it says `YOUR_API_KEY_HERE`.

3. **Run the App:**
   ```bash
   python weather_app.py
   ```
