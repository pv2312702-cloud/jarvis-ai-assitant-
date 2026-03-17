import pyttsx3
import speech_recognition as sr
import datetime
import webbrowser
import os
import subprocess
import pyautogui
import psutil
import requests
import wikipedia
import pyjokes
import wolframalpha
import json
import threading
import time
import urllib.parse

engine = pyttsx3.init()
engine.setProperty('rate', 190)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

WOLFRAM_APP_ID = "RVVTEEG5YU"

class JarvisAI:
    def __init__(self):
        self.preferences = self.load_preferences()
        self.schedule = self.load_schedule()
        self.contacts = self.load_contacts()
        self.user_name = self.preferences.get('name', 'sir')
        
    def load_preferences(self):
        try:
            with open('jarvis_preferences.json', 'r') as f:
                return json.load(f)
        except:
            return {'name': 'sir', 'home_temp': 22}
    
    def save_preferences(self):
        with open('jarvis_preferences.json', 'w') as f:
            json.dump(self.preferences, f)
    
    def load_schedule(self):
        try:
            with open('jarvis_schedule.json', 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_schedule(self):
        with open('jarvis_schedule.json', 'w') as f:
            json.dump(self.schedule, f)
    
    def load_contacts(self):
        try:
            with open('jarvis_contacts.json', 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_contacts(self):
        with open('jarvis_contacts.json', 'w') as f:
            json.dump(self.contacts, f)
    
    def add_contact(self, name, number):
        self.contacts[name.lower()] = number
        self.save_contacts()
    
    def get_contact(self, name):
        return self.contacts.get(name.lower())

jarvis_ai = JarvisAI()

def speak(text):
    print(f"JARVIS: {text}")
    engine.say(text)
    engine.runAndWait()

def listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("\n[Listening...]")
        r.pause_threshold = 1
        r.energy_threshold = 300
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=10, phrase_time_limit=10)
            print("[Processing...]")
            query = r.recognize_google(audio, language='en-in')
            print(f"You: {query}")
            return query.lower()
        except:
            return ""

# WhatsApp Functions
def send_whatsapp_message(contact_name, message):
    """Send WhatsApp message using WhatsApp Web"""
    try:
        # Get contact number
        number = jarvis_ai.get_contact(contact_name)
        
        if not number:
            speak(f"I don't have {contact_name}'s number. Please add it first")
            return False
        
        # Format message for URL
        message_encoded = urllib.parse.quote(message)
        
        # Open WhatsApp Web with pre-filled message
        url = f"https://web.whatsapp.com/send?phone={number}&text={message_encoded}"
        webbrowser.open(url)
        
        speak(f"Opening WhatsApp to send message to {contact_name}")
        speak("Please wait for WhatsApp to load, then press Enter to send")
        
        # Wait for user to load WhatsApp and press Enter
        time.sleep(8)
        pyautogui.press('enter')
        
        speak(f"Message sent to {contact_name}")
        return True
        
    except Exception as e:
        speak("Unable to send WhatsApp message")
        return False

def add_whatsapp_contact(name, number):
    """Add contact with phone number"""
    # Remove spaces and ensure country code
    number = number.replace(' ', '').replace('-', '')
    if not number.startswith('+'):
        number = '+91' + number  # Default to India, change as needed
    
    jarvis_ai.add_contact(name, number)
    speak(f"Contact {name} added with number {number}")

def open_whatsapp():
    """Open WhatsApp Desktop or Web"""
    try:
        # Try to open WhatsApp Desktop app
        subprocess.Popen('whatsapp.exe')
        speak("Opening WhatsApp")
    except:
        # Fallback to WhatsApp Web
        webbrowser.open("https://web.whatsapp.com")
        speak("Opening WhatsApp Web")

def get_answer(question):
    try:
        client = wolframalpha.Client(WOLFRAM_APP_ID)
        res = client.query(question)
        return next(res.results).text
    except:
        return None

def execute_command(query):
    if not query:
        return True
    
    # WhatsApp Commands
    if 'open whatsapp' in query:
        open_whatsapp()
    
    elif 'whatsapp message' in query or 'send whatsapp' in query or 'message on whatsapp' in query:
        speak("Who should I message?")
        contact = listen()
        if contact:
            speak("What's the message?")
            message = listen()
            if message:
                send_whatsapp_message(contact, message)
    
    elif 'add contact' in query or 'save contact' in query:
        speak("What's the contact name?")
        name = listen()
        if name:
            speak("What's the phone number?")
            number = listen()
            if number:
                # Convert spoken number to digits
                number_str = number.replace('zero', '0').replace('one', '1').replace('two', '2')
                number_str = number_str.replace('three', '3').replace('four', '4').replace('five', '5')
                number_str = number_str.replace('six', '6').replace('seven', '7').replace('eight', '8').replace('nine', '9')
                number_str = ''.join(filter(str.isdigit, number_str))
                add_whatsapp_contact(name, number_str)
    
    elif 'show contacts' in query or 'list contacts' in query:
        if jarvis_ai.contacts:
            speak("Your contacts:")
            for name in jarvis_ai.contacts.keys():
                speak(name)
        else:
            speak("No contacts saved")
    
    # Learn user name
    elif 'my name is' in query:
        name = query.split('my name is')[-1].strip()
        jarvis_ai.preferences['name'] = name
        jarvis_ai.save_preferences()
        speak(f"Nice to meet you, {name}")
    
    # Greetings
    elif 'hello' in query or 'hi' in query:
        speak(f"Hello {jarvis_ai.user_name}! How may I assist you?")
    
    # Time and Date
    elif 'time' in query:
        speak(f"It's {datetime.datetime.now().strftime('%I:%M %p')}")
    
    elif 'date' in query:
        speak(f"Today is {datetime.datetime.now().strftime('%B %d, %Y')}")
    
    # Questions
    elif 'what is' in query or 'who is' in query or 'define' in query:
        speak("Let me find that")
        answer = get_answer(query)
        if answer:
            speak(answer)
        else:
            webbrowser.open(f"https://www.google.com/search?q={query}")
            speak("Searching on the web")
    
    # Web Search
    elif 'search' in query:
        search_term = query.replace('search', '').strip()
        webbrowser.open(f"https://www.google.com/search?q={search_term}")
        speak("Here are the results")
    
    elif 'youtube' in query:
        webbrowser.open("https://www.youtube.com")
        speak("Opening YouTube")
    
    elif 'weather' in query:
        try:
            response = requests.get("https://wttr.in/Delhi?format=%C+%t", timeout=3)
            speak(f"Weather: {response.text}")
        except:
            speak("Unable to fetch weather")
    
    elif 'news' in query:
        webbrowser.open("https://news.google.com")
        speak("Opening news")
    
    # System Control
    elif 'screenshot' in query:
        screenshot = pyautogui.screenshot()
        path = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        screenshot.save(path)
        speak("Screenshot saved")
    
    elif 'calculate' in query:
        try:
            expression = query.replace('calculate', '').strip()
            result = eval(expression.replace('x', '*').replace('plus', '+').replace('minus', '-'))
            speak(f"Answer is {result}")
        except:
            speak("Unable to calculate")
    
    elif 'open' in query:
        apps = {'calculator': 'calc.exe', 'notepad': 'notepad.exe', 'chrome': 'chrome.exe'}
        for app_name, app_exe in apps.items():
            if app_name in query:
                subprocess.Popen(app_exe)
                speak(f"Opening {app_name}")
                break
    
    elif 'volume up' in query:
        pyautogui.press('volumeup', presses=5)
        speak("Volume increased")
    
    elif 'volume down' in query:
        pyautogui.press('volumedown', presses=5)
        speak("Volume decreased")
    
    elif 'mute' in query:
        pyautogui.press('volumemute')
        speak("Muted")
    
    elif 'joke' in query:
        speak(pyjokes.get_joke())
    
    # Identity
    elif 'who are you' in query:
        speak("I am JARVIS with WhatsApp integration")
    
    elif 'how are you' in query:
        speak("All systems operational")
    
    # Exit
    elif 'exit' in query or 'goodbye' in query:
        speak(f"Goodbye {jarvis_ai.user_name}")
        return False
    
    else:
        speak("Not sure. Try rephrasing")
    
    return True

if __name__ == "__main__":
    speak("JARVIS online with WhatsApp integration")
    speak(f"Welcome {jarvis_ai.user_name}")
    
    while True:
        query = listen()
        
        if query and 'jarvis' in query:
            speak("Yes sir")
            command = query.replace('jarvis', '').strip()
            if command:
                if not execute_command(command):
                    break
            else:
                command = listen()
                if command:
                    if not execute_command(command):
                        break
