import os
import subprocess
import webbrowser
import pyttsx3
import speech_recognition as sr
import re

# Initialize text-to-speech engine
engine = pyttsx3.init()
engine.setProperty("rate", 150)

def speak(text):
    """Convert text to speech."""
    engine.say(text)
    engine.runAndWait()

def listen():
    """Listen for a voice command and return the recognized text."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source)
        try:
            return recognizer.recognize_google(audio).lower()
        except sr.UnknownValueError:
            return "I didn't understand that."
        except sr.RequestError as e:
            return f"Request error: {e}"

def extract_percentage(command):
    """Extract percentage from command if present."""
    match = re.search(r'(\d+)%', command)
    if match:
        return int(match.group(1))
    return None

def adjust_volume(command):
    """Adjust system volume based on voice command."""
    current_volume = int(subprocess.check_output("osascript -e 'output volume of (get volume settings)'", shell=True).strip())    
    if any(word in command for word in ["increase", "up"]):
        percentage = extract_percentage(command)
        new_volume = min(100, current_volume + (percentage if percentage else 10))
        os.system(f"osascript -e 'set volume output volume {new_volume}'")
        speak(f"Volume increased to {new_volume}%")
    elif any(word in command for word in ["decrease", "down", "reduce", "lower"]):
        percentage = extract_percentage(command)
        new_volume = max(0, current_volume - (percentage if percentage else 10))
        os.system(f"osascript -e 'set volume output volume {new_volume}'")
        speak(f"Volume decreased to {new_volume}%")
    elif "set volume" in command:
        value = extract_percentage(command)
        if value:
            os.system(f"osascript -e 'set volume output volume {value}'")
            speak(f"Volume set to {value}%")
        else:
            speak("Please specify the volume percentage.")
    else:
        speak("Please specify whether to increase, decrease, or set a specific volume.")

def adjust_brightness(command):
    """Adjust screen brightness based on voice command."""
    try:
        # Try using the brightness utility
        current_brightness = float(subprocess.check_output("brightness -l | grep brightness | awk '{print $4}'", shell=True).strip())
        if any(word in command for word in ["increase", "up"]):
            percentage = extract_percentage(command)
            new_brightness = min(1.0, current_brightness + (percentage / 100.0 if percentage else 0.1))
            os.system(f"brightness {new_brightness}")
            speak(f"Brightness increased to {int(new_brightness * 100)}%")
        elif any(word in command for word in ["decrease", "down", "reduce", "lower"]):
            percentage = extract_percentage(command)
            new_brightness = max(0.0, current_brightness - (percentage / 100.0 if percentage else 0.1))
            os.system(f"brightness {new_brightness}")
            speak(f"Brightness decreased to {int(new_brightness * 100)}%")
        elif "set brightness" in command:
            value = extract_percentage(command)
            if value:
                new_brightness = value / 100.0
                os.system(f"brightness {new_brightness}")
                speak(f"Brightness set to {value}%")
            else:
                speak("Please specify the brightness percentage.")
        else:
            speak("Please specify whether to increase, decrease, or set a specific brightness.")
    except (subprocess.CalledProcessError, ValueError):
        # Fallback to AppleScript
        if any(word in command for word in ["increase", "up"]):
            speak("Increasing brightness.")
            os.system("osascript -e 'tell application \"System Events\" to key code 144'")
        elif any(word in command for word in ["decrease", "down", "reduce", "lower"]):
            speak("Decreasing brightness.")
            os.system("osascript -e 'tell application \"System Events\" to key code 145'")
        else:
            speak("I encountered an issue adjusting the brightness. Please ensure the brightness utility is installed.")
            
def open_folder(command):
    """Open a folder by name."""
    folder_name = command.replace("open folder", "").strip()
    folder_name = folder_name.replace("go to", "").strip()  # Allow variations like 'go to'
    base_path = os.path.expanduser("~/")  # Start from home directory
    folder_path = os.path.join(base_path, folder_name)
    
    if os.path.exists(folder_path) and os.path.isdir(folder_path):
        subprocess.run(["open", folder_path])
        speak(f"Opening {folder_name} folder")
    else:
        speak(f"Folder {folder_name} not found. Please check the name.")

def execute_command(command):
    """Execute voice commands."""
    if "open" in command and "folder" in command:
        open_folder(command)

    elif "open" in command:
        app_name = command.replace("open", "").strip()
        speak(f"Opening {app_name}")
        try:
            subprocess.run(["open", f"/Applications/{app_name}.app"])
        except Exception:
            speak(f"Unable to open {app_name}. Please check the app name.")

    elif "close" in command:
        app_name = command.replace("close", "").strip()
        speak(f"Closing {app_name}")
        os.system(f"pkill {app_name}")

    elif "search" in command:
        query = command.replace("search", "").strip()
        speak(f"Searching Google for {query}")
        webbrowser.open(f"https://www.google.com/search?q={query}")

    elif any(word in command for word in ["go to", "website", "open site"]):
        site = command.replace("go to", "").replace("open site", "").strip()
        speak(f"Opening website {site}")
        if not site.startswith("http"):
            site = "http://" + site
        webbrowser.open(site)

    elif "take screenshot" in command or "take a screenshot" in command:
        speak("Taking a screenshot")
        os.system("screencapture ~/Desktop/screenshot.jpg")

    elif "brightness" in command or "light" in command:
        adjust_brightness(command)

    elif "volume" in command or "sound" in command:
        adjust_volume(command)

    elif "suspend" in command:
        speak("Suspending computer")
        os.system("pmset sleepnow")

    elif "reboot" in command:
        speak("Rebooting computer")
        os.system("sudo reboot")

    elif "shutdown" in command or "power off" in command:
        speak("Shutting down computer")
        os.system("sudo shutdown -h now")

    elif "exit" in command or "quit" in command:
        speak("Goodbye!")
        exit()

    else:
        speak("Sorry, I don't know that command.")

if _name_ == "_main_":
    speak("How can I assist you?")
    while True:
        command = listen()
        print(f"Command: {command}")
        execute_command(command)