from configparser import ConfigParser

#config_object = ConfigParser()
#config_object.read("config.ini")
#technieker_sel = config_object["TECHNIEKERS"]
#technieker_sell = technieker_sel["technieker_sel"]

def selTechniekers():
    technieker_sel= [('Lemaire', 'Ivan', 'ESA/TAU'),
                    ('Bollens', 'Mark', 'ESA/TAU'),
                    ('Konings', 'Patrick', 'ESA/TAU'),
                    ('Kenens', 'Christoph', 'ESA/TAU'),
                    ('Devalckeneer', 'Michel', 'ESA/TAU'),
                    ('De Rango', 'Marco', 'ESA/TAU'),
                    ('De Bruyn', 'Jesse', 'ESA/TAU'),
                    ('Franken', 'Tijl', 'ESA/TAU'),
                    ('Islam Rakib', 'Mohammad', 'ESA/TAU'),
                    ('De Somviele', 'Luc', 'ESA/TAU'),
                    ('Clerix', 'Jan Willem', 'ESA/TAM'),
                    ('De Bell', 'Gert', 'ESA/TAM'),
                    ('Covens', 'Carl', 'ESA/TAM'),
                    ('De Bruyn', 'Wim', 'ESA/TAM'),
                    ('De Vynck', 'Yannick', 'ESA/TAM'),
                    ('Wouters', 'Sven', 'ESA/TAM'),
                    ('Van Bogaert', 'Ivo', 'ESA/TAM'),
                    ('Dingemans', 'Jolien', 'ESA/TAM'),
                    ('Gobbaert', 'Maarten', 'ESA/TAM'),
                    ('Van Loon', 'Greggory', 'ESA/TAM'),
                    ('Van Hoey', 'Jana', 'ESA/TAM'),
                    ('Thans', 'Tom', 'ESA/TAM'),
                    ('Stoop', 'Jarrid', 'ESA/TAM'),
                    ('Segers', 'Quinten', 'ESA/TAM'),
                    ('De Schepper', 'Jonas', 'ESA/TAB'),
                    ('Van de Wiel', 'Patrick', 'ESA/TAB'),
                    ('Van Roy', 'Dirk', 'ESA/TAB'),
                    ('Vinck', 'Sooi', 'ESA/TAB'),
                    ('Van de Wauwer', 'Steffan', 'ESA/TAB'),
                    ('Hyde', 'Robbe', 'ESA/TAB'),
                    ('Reijnders', 'Bas', 'ESA/TAB'),
                    ('Van den Ouweland', 'Luc', 'ESA/TAB'),
                    ('Crauwels', 'Frode', 'ESA/TAB'),
                    ('Schillemans', 'Bart', 'ESA/TAB'),
                    ('Daemen', 'Frederick', 'ESA/TAB'),
                    ('Jiang', 'Shu', 'ESA/TAB'),
                    ('Verhaegen', 'Robbe', 'ESA/TAB'),
        ]
    lst_sel=[]

    print (len(technieker_sel))
    for i in range(len(technieker_sel)):
        #print (technieker_sel[i])
        for j in range(len(technieker_sel[i])):
            if technieker_sel[i][j] == "ESA/TAU":
                #print(technieker_sel[i])
                lst_sel.append(technieker_sel[i])

    print(lst_sel)
    return (lst_sel)
    
selTechniekers()