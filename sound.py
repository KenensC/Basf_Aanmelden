import pyttsx3
import time
from main import voornaam
speaker = pyttsx3.init()
speaker.say('Good morning marco, happy birthday')
speaker.say('How are you')
speaker.runAndWait()

#import pyttsx3

#def tekst_naar_spraak(tekst, taal='nl'):
# Initialiseer de TTS-engine
#    engine = pyttsx3.init()

    # Opties aanpassen (snelheid en volume)
#    engine.setProperty('rate', 150) # Spreeksnelheid (woorden per minuut)
#    engine.setProperty('volume', 0.9) # Volume (0.0 tot 1.0)

    # Optioneel: beschikbare stemmen bekijken
#    stemmen = engine.getProperty('voices')
#    for stem in stemmen:
#        if taal in stem.id.lower():
#            engine.setProperty('voice', stem.id)
#        break

    # Spreek de tekst uit
#    engine.say(tekst)
#    engine.runAndWait()

#if __name__ == "__main__":
#    tekst = input("Voer de tekst in die je wilt omzetten naar spraak: ")
#    tekst_naar_spraak(tekst)
