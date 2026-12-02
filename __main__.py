########################## Import ########################

import datetime
import threading
import time
import tkinter as tk
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import About
#import pyttsx3
#import sqlite3
#import sound


from cv2 import destroyAllWindows

########################## GUI maken ##########################

root = tk.Tk()
width_value = root.winfo_screenwidth()
width_geo = root.winfo_screenwidth
heigth_value = root.winfo_screenheight()
root.title(" Online Analyse Basf ")
# root.geometry("%dx%d+0+0" % (width_value, heigth_value))
# root.geometry("550x600+250+200")
root.resizable(0, 0)
background='light blue'
root.configure(background=background)



########################## Frames ##########################


titleFrame = tk.Frame(root,background=background)
titleFrame.pack()
topFrame = tk.Frame(root,background=background)
topFrame.pack()
middleFrame = tk.Frame(root,background=background)
middleFrame.pack()
bottomFrame = tk.Frame(root,background=background)
bottomFrame.pack(side=BOTTOM, fill=X)

########################## Var ###########################
ESATAU, ESATAB, ESATAM, CLEAR = tk.BooleanVar(), tk.BooleanVar(), tk.BooleanVar(), tk.BooleanVar()
fil_lijst = []
groep = ""

########################## Labels #########################

theLabel = tk.Label(titleFrame, text=f" Aanwezigheid {groep}", font=('Ariel', 20, 'italic', 'underline'), relief=tk.RAISED, width=35,background=background)
theLabel.grid(row=0, column=1)
l1 = tk.Label(topFrame, text="Naam", font=('Ariel', 16, 'italic'),background=background, anchor="w").grid(row=1, column=0, padx=(10,150))
l2 = tk.Label(topFrame, text="Status", font=('Ariel', 16, 'italic'),background=background).grid(row=1, column=1, padx=(20,40))
#l3 = tk.Label(topFrame, text="Info", font=('Ariel', 16, 'italic')).grid(row=1, column=2, padx=(20,80))
# l4 = tk.Label(topFrame, text="Set", font=('Ariel', 16, 'italic')).grid(row=2, column=4, padx=(20,20))
labelStatus = tk.Label(root, font=("Ariel", 16, "italic"),background=background, bd=1, pady=30)
labelterugMelding = tk.Label(bottomFrame, font=("Ariel", 10, "italic"),background=background, relief=tk.SUNKEN, bd=1,
                             anchor="w", width=55)
labelDate = Label(bottomFrame, text="", font=("Times", 10),background=background)


############################ Classes ######################

class Persoon:
    def __init__(self, naam, voornaam, groep):
        self.naam = naam
        self.voornaam = voornaam
        self.volledigeNaam = self.voornaam + " " + self.naam
        self.groep = groep
        self.aangemeld = False
        self.bg = "red"


########################### Lists #########################

lijst = [
    Persoon('Lemaire', 'Ivan', 'ESA/TAU'),
    Persoon('Bollens', 'Mark', 'ESA/TAU'),
    Persoon('Konings', 'Patrick', 'ESA/TAU'),
    Persoon('Kenens', 'Christoph', 'ESA/TAU'),
    Persoon('Devalckeneer', 'Michel', 'ESA/TAU'),
    Persoon('De Rango', 'Marco', 'ESA/TAU'),
    Persoon('De Bruyn', 'Jesse', 'ESA/TAU'),
    Persoon('Franken', 'Tijl', 'ESA/TAU'),
    Persoon('Islam Rakib', 'Mohammad', 'ESA/TAU'),
    Persoon('De Somviele', 'Luc', 'ESA/TAU'),
    Persoon('Clerix', 'Jan Willem', 'ESA/TAM'),
    Persoon('De Bell', 'Gert', 'ESA/TAM'),
    Persoon('Covens', 'Carl', 'ESA/TAM'),
    Persoon('De Bruyn', 'Wim', 'ESA/TAM'),
    Persoon('De Vynck', 'Yannick', 'ESA/TAM'),
    Persoon('Wouters', 'Sven', 'ESA/TAM'),
    Persoon('Van Bogaert', 'Ivo', 'ESA/TAM'),
    Persoon('Dingemans', 'Jolien', 'ESA/TAM'),
    Persoon('Gobbaert', 'Maarten', 'ESA/TAM'),
    Persoon('Van Loon', 'Greggory', 'ESA/TAM'),
    Persoon('Van Hoey', 'Jana', 'ESA/TAM'),
    Persoon('Thans', 'Tom', 'ESA/TAM'),
    Persoon('Stoop', 'Jarrid', 'ESA/TAM'),
    Persoon('Segers', 'Quinten', 'ESA/TAM'),
    Persoon('De Schepper', 'Jonas', 'ESA/TAB'),
    Persoon('Van de Wiel', 'Patrick', 'ESA/TAB'),
    Persoon('Van Roy', 'Dirk', 'ESA/TAB'),
    Persoon('Vinck', 'Sooi', 'ESA/TAB'),
    Persoon('Van de Wauwer', 'Steffan', 'ESA/TAB'),
    Persoon('Hyde', 'Robbe', 'ESA/TAB'),
    Persoon('Reijnders', 'Bas', 'ESA/TAB'),
    Persoon('Van den Ouweland', 'Luc', 'ESA/TAB'),
    Persoon('Crauwels', 'Frode', 'ESA/TAB'),
    Persoon('Schillemans', 'Bart', 'ESA/TAB'),
    Persoon('Daemen', 'Frederick', 'ESA/TAB'),
    Persoon('Jiang', 'Shu', 'ESA/TAB'),
    Persoon('Verhaegen', 'Robbe', 'ESA/TAB'),
]

########################### ProggressBar ###################

progBarVar = IntVar()
progBar = ttk.Progressbar(bottomFrame, orient=HORIZONTAL, length=110, var=progBarVar)
progBar.config(mode="determinate", maximum=10, value=0)

aantalTechniekers = 0


########################## Functions #######################
def groepSelectie():
    global fil_lijst
    global groep
    if ESATAU.get() == True and ESATAB.get() == False and ESATAM.get() == False and CLEAR.get() == False:
        groep = "ESA/TAU"
        filter_lijst()
    elif ESATAU.get() == False and ESATAB.get() == True and ESATAM.get() == False and CLEAR.get() == False:
        groep = "ESA/TAB"
        filter_lijst()
    elif ESATAU.get() == False and ESATAB.get() == False and ESATAM.get() == True and CLEAR.get() == False:
        groep = "ESA/TAM"
        filter_lijst()
    elif ESATAU.get() == False and ESATAB.get() == False and ESATAM.get() == False and CLEAR.get() == True:
        groep = "NONE"
        filter_lijst()




def updateTime():
    now = datetime.datetime.now()
    time_string = now.strftime("Datum: %d-%m-%Y  Tijd:  %H:%M:%S")
    print(time_string)
    labelDate["text"] = time_string


def filter_lijst():
    global fil_lijst
    if groep=='NONE':
        clearFrame()
    else:
        for item in lijst:
            if item.groep == groep:
                fil_lijst.append(item)
                print(item.naam)
                knoppen()


# if groep == "":
#  fil_lijst.clear()
#  knoppen()
# print("lijst leeg")


def startClock():
    while True:
        updateTime()
        time.sleep(1)


def techniek():
    print("Hiermee open ik de databank")
    # open(Techniekers.py)
    pass


def functie_exit():
    mbox = messagebox.askquestion("Exit", "Bent u zeker om het program te verlaten?", icon="warning")
    if mbox == "yes":
        destroyAllWindows
        root.destroy()
    else:
        pass


def on_progress_bar_updated(*args):
    # when the progress bar reaches 100, it wraps around to 0
    if progBarVar.get() == 0:
        progBar.stop()
        labelterugMelding["text"] = ""


progBarVar.trace('w', on_progress_bar_updated)


def setStatus(label2: tk.Label, terugMelding):
    print(str(terugMelding))
    label2["text"] = str(terugMelding)


def setStatusBalk(label: tk.Label, aantalTechniekers):
    if aantalTechniekers == 0:
        label["text"] = "Iedereen naar huis, geen techniekers aanwezig!"
    elif aantalTechniekers == 1:
        label["text"] = str(aantalTechniekers) + " Technieker Aanwezig "
    else:
        label["text"] = str(aantalTechniekers) + " Techniekers Aanwezig "


terugMelding = tk.Label

#def meldAan(b: tkMac.Button, item: Persoon, label: tk.Label):
def meldAan(b: Button, item: Persoon, label: tk.Label):

    global aantalTechniekers
    if not item.aangemeld:
        terugMelding = (" " + item.voornaam + " is aangemeld.")
        print(item.voornaam + " is aangemeld.")
        b["bg"] = "green"
        b["text"] = "Aangemeld"
        item.aangemeld = True
        aantalTechniekers = aantalTechniekers + 1
    else:
        terugMelding = (" " + item.voornaam + " is afgemeld.")
        print(item.voornaam + " is afgemeld.")
        b["bg"] = "red"
        b["text"] = "Afgemeld"
        item.aangemeld = False
        aantalTechniekers = aantalTechniekers - 1
    setStatusBalk(label, aantalTechniekers)
    setStatus(labelterugMelding, terugMelding)
    progBar.start()
    print(progBar["value"])


def clearFrame():
    # destroy all widgets from frame
    for widget in middleFrame.winfo_children():
        widget.destroy()

    # this will clear frame and frame will be empty
    # if you want to hide the empty panel then
    middleFrame.pack_forget()


def knoppen():
    i = 0
    if len(fil_lijst) == 0:
        print(len(fil_lijst))
        clearFrame()
    else:
        for item in fil_lijst:
            # Labels voor de drukknoppen maken
            label = tk.Label(middleFrame, text=item.volledigeNaam, background=background, font=('Ariel', 12),).grid(row=i, column=0, pady=10)
            # Drukknoppen maken (pad hier geef je de grote van de knop mee weer)
            b = Button(middleFrame, text="Afgemeld", fg="black", bg=item.bg, width=15, height=2,
                             highlightbackground=background)
            b["command"] = lambda b=b, item=item: meldAan(b, item, labelStatus)
            b.grid(row=i, column=1, sticky="w", padx=75, pady=10)
            # Invoervakken definieren
            #label2 = tk.Label(middleFrame, text="Import status", font=('Ariel', 12),).grid(row=i, column=2, pady=10)
            #stringVar = tk.StringVar()
            #tk.Entry(middleFrame, textvariable=stringVar, font=('Ariel', 10)).grid(row=i, column=2, sticky="w")
            #t = Button(middleFrame, text="Tijd", fg="black", padx=10, pady=10, width=1, height=1,
            #                 highlightbackground="white")
            # t["command"] = lambda t=t, item=item: meldAan(t, item, labelStatus)
            #t.grid(row=i, column=4)
            i += 1
            print(i)



########################## Menu ############################

menuBar = tk.Menu(root,background=background)
root.config(menu=menuBar)
file = tk.Menu(menuBar, tearoff=0)
techniekers = tk.Menu(menuBar, tearoff=0)
about = tk.Menu(menuBar, tearoff=0)
cluster = tk.Menu(menuBar, tearoff=0)
SAP = tk.Menu(menuBar, tearoff=0)
menuBar.add_cascade(label="File", menu=file)
menuBar.add_cascade(label="Techniekers", menu=techniekers)
menuBar.add_cascade(label="About", menu=about)
file.add_cascade(label="Cluster", menu=cluster)
cluster.add_checkbutton(label="ESA/TAU", variable=ESATAU, command=groepSelectie)
cluster.add_checkbutton(label="ESA/TAB", variable=ESATAB, command=groepSelectie)
cluster.add_checkbutton(label="ESA/TAM", variable=ESATAM, command=groepSelectie)
file.add_command(label="Exit", command=functie_exit)
techniekers.add_command(label="Techniekers")
about.add_command(label="About", command=About.main)


############################## Label packs #####################
labelStatus.pack(side=TOP, fill=X)
labelDate.pack(anchor="e")
progBar.pack(side=RIGHT)
labelterugMelding.pack(side=LEFT, fill=X)

t1 = threading.Thread(target=startClock)
t1.start()

root.mainloop()