import customtkinter as ctk
from PIL import Image
import os
from datetime import datetime

# Import des pages
from modules.accueil import AccueilFrame
from modules.inscription import InscriptionFrame
from modules.presence import PresenceFrame
from modules.historique import HistoriqueFrame
from modules.liste import ListeFrame

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- CONFIGURATION DE LA FENÊTRE ---
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        self.geometry(f"{screen_width}x{screen_height}+0+0")
        self.title("SCAI")
        ctk.set_appearance_mode("Dark")

        # --- CONFIGURATION DE LA GRILLE PRINCIPALE ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- CRÉATION DE LA SIDEBAR ---
        self.create_sidebar()

        # --- CONTENEUR DES PAGES ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # --- DICTIONNAIRE DES FRAMES ---
        self.frames = {}
        self.frames["accueil"] = AccueilFrame(master=self.main_frame)
        self.frames["inscription"] = InscriptionFrame(master=self.main_frame)
        self.frames["presence"] = PresenceFrame(master=self.main_frame)
        self.frames["historique"] = HistoriqueFrame(master=self.main_frame)
        self.frames["liste"] = ListeFrame(master=self.main_frame)

        # --- Callback pour mise à jour automatique de l'historique ---
        self.frames["presence"].historique_callback = self.frames["historique"].rafraichir_historique

        # --- CONFIGURATION DES BOUTONS ---
        self.home_button.configure(command=lambda: self.select_page("accueil", self.home_button))
        self.presence_button.configure(command=lambda: self.select_page("presence", self.presence_button))
        self.inscription_button.configure(command=lambda: self.select_page("inscription", self.inscription_button))
        self.history_button.configure(command=lambda: self.select_page("historique", self.history_button))
        self.liste_button.configure(command=lambda: self.select_page("liste", self.liste_button))

        # --- PAGE PAR DÉFAUT ---
        self.select_page("accueil", self.home_button)
        self.update_time()

    # ---------------- METHODES DE SIDEBAR ----------------
    def create_sidebar(self):
        self.nav_frame = ctk.CTkFrame(self, width=300, corner_radius=0, fg_color="#F5F5F5")
        self.nav_frame.grid(row=0, column=0, sticky="nsw")
        self.nav_frame.grid_propagate(False)

        assets_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        try:
            logo_path = os.path.join(assets_path, "1757760161617.jpg")
            if os.path.exists(logo_path):
                logo_pil = Image.open(logo_path).resize((120, 120), Image.LANCZOS)
                logo_ctk = ctk.CTkImage(logo_pil, size=(120, 120))
                self.logo_label = ctk.CTkLabel(self.nav_frame, image=logo_ctk, text="", fg_color="transparent")
                self.logo_label.grid(row=0, column=0, pady=20, padx=20)
            else:
                self.logo_label = ctk.CTkLabel(self.nav_frame, text="SCAI🌐", font=ctk.CTkFont(family="Poppins", size=28, weight="bold"), text_color="#110038")
                self.logo_label.grid(row=0, column=0, pady=20, padx=20)
        except Exception as e:
            print(f"Erreur lors du chargement du logo : {e}")
            self.logo_label = ctk.CTkLabel(self.nav_frame, text="SCAI🌐", font=ctk.CTkFont(family="Poppins", size=28, weight="bold"), text_color="#110038")
            self.logo_label.grid(row=0, column=0, pady=20, padx=20)

        # Heure / date
        time_font = ctk.CTkFont(family="Roboto", size=30, weight="bold")
        date_font = ctk.CTkFont(family="Roboto", size=16)
        self.time_label = ctk.CTkLabel(self.nav_frame, text="", font=time_font, text_color="#110038")
        self.time_label.grid(row=1, column=0, pady=(0, 5))
        self.date_label = ctk.CTkLabel(self.nav_frame, text="", font=date_font, text_color="#4F4F4F")
        self.date_label.grid(row=2, column=0, pady=(0, 30))

        # Icônes
        self.home_icon = ctk.CTkImage(Image.open(os.path.join(assets_path, "home.png")), size=(24, 24))
        self.presence_icon = ctk.CTkImage(Image.open(os.path.join(assets_path, "presence.png")), size=(24, 24))
        self.inscription_icon = ctk.CTkImage(Image.open(os.path.join(assets_path, "camera.png")), size=(24, 24))
        self.history_icon = ctk.CTkImage(Image.open(os.path.join(assets_path, "history.png")), size=(24, 24))
        self.liste_icon = ctk.CTkImage(Image.open(os.path.join(assets_path, "list.png")), size=(24, 24))

        button_font = ctk.CTkFont(family="Montserrat", size=20, weight="bold")
        button_width = 250
        button_height = 60
        current_row = 3

        self.home_button = ctk.CTkButton(self.nav_frame, text=" Accueil", image=self.home_icon, compound="left",
                                          font=button_font, height=button_height, width=button_width,
                                          text_color="black", hover_color="#00B8AF", fg_color="transparent")
        self.home_button.grid(row=current_row, column=0, sticky="ew", padx=15, pady=(5, 0))
        current_row += 1
        self.create_separator(self.nav_frame, current_row)
        current_row += 1

        self.presence_button = ctk.CTkButton(self.nav_frame, text=" Présence", image=self.presence_icon, compound="left",
                                              font=button_font, height=button_height, width=button_width,
                                              text_color="black", hover_color="#00B8AF", fg_color="transparent")
        self.presence_button.grid(row=current_row, column=0, sticky="ew", padx=15, pady=(5, 0))
        current_row += 1
        self.create_separator(self.nav_frame, current_row)
        current_row += 1

        self.inscription_button = ctk.CTkButton(self.nav_frame, text=" Inscription", image=self.inscription_icon, compound="left",
                                                 font=button_font, height=button_height, width=button_width,
                                                 text_color="black", hover_color="#00B8AF", fg_color="transparent")
        self.inscription_button.grid(row=current_row, column=0, sticky="ew", padx=15, pady=(5, 0))
        current_row += 1
        self.create_separator(self.nav_frame, current_row)
        current_row += 1

        self.history_button = ctk.CTkButton(self.nav_frame, text=" Historique", image=self.history_icon, compound="left",
                                             font=button_font, height=button_height, width=button_width,
                                             text_color="black", hover_color="#00B8AF", fg_color="transparent")
        self.history_button.grid(row=current_row, column=0, sticky="ew", padx=15, pady=(5, 0))
        current_row += 1
        self.create_separator(self.nav_frame, current_row)
        current_row += 1

        self.liste_button = ctk.CTkButton(self.nav_frame, text=" Liste", image=self.liste_icon, compound="left",
                                          font=button_font, height=button_height, width=button_width,
                                          text_color="black", hover_color="#00B8AF", fg_color="transparent")
        self.liste_button.grid(row=current_row, column=0, sticky="ew", padx=15, pady=(5, 0))
        current_row += 1
        self.create_separator(self.nav_frame, current_row)

        self.buttons = [self.home_button, self.presence_button, self.inscription_button, self.history_button, self.liste_button]

        # --- Ajout de l'image 'logo.png' en bas de la sidebar ---
        try:
            logo_bottom_path = os.path.join(assets_path, "logo_ispm.png")
            if os.path.exists(logo_bottom_path):
                # Ouvrir et redimensionner l'image
                logo_bottom_pil = Image.open(logo_bottom_path).resize((100, 100), Image.LANCZOS)
                logo_bottom_ctk = ctk.CTkImage(logo_bottom_pil, size=(150, 150))
                
                # Créer un label pour l'image
                self.logo_bottom_label = ctk.CTkLabel(self.nav_frame, image=logo_bottom_ctk, text="", fg_color="transparent")
                self.logo_bottom_label.grid(row=100, column=0, pady=(50, 20), padx=20, sticky="s")
                # Utilisation d'une grande valeur pour `row` pour s'assurer que c'est en bas
                self.nav_frame.grid_rowconfigure(100, weight=1)

            else:
                print("Le fichier logo.png n'a pas été trouvé dans le dossier assets.")
        except Exception as e:
            print(f"Erreur lors du chargement de logo.png : {e}")


    # ---------------- UTILITAIRES ----------------
    def update_time(self):
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        current_date = now.strftime("%d %B %Y")
        self.time_label.configure(text=current_time)
        self.date_label.configure(text=current_date)
        self.after(1000, self.update_time)

    def create_separator(self, parent_frame, row_number):
        separator = ctk.CTkFrame(parent_frame, height=2, corner_radius=0, fg_color="gray70")
        separator.grid(row=row_number, column=0, sticky="ew", padx=30, pady=(5, 5))

    # ---------------- NAVIGATION DES PAGES ----------------
    def select_page(self, page_name, selected_button):
        # --- Surbrillance du bouton ---
        active_color = "#008CFF"
        inactive_color = "transparent"
        for button in self.buttons:
            if button == selected_button:
                button.configure(fg_color=active_color)
            else:
                button.configure(fg_color=inactive_color)

        # --- Affichage de la frame ---
        for frame in self.frames.values():
            frame.grid_forget()
        frame_to_show = self.frames[page_name]
        frame_to_show.grid(row=0, column=0, sticky="nsew")

        # --- Détection seulement via le bouton ---
        # Ne rien faire ici pour la page "presence"

        # --- Historique mise à jour si page historique ---
        if page_name == "historique":
            self.frames["historique"].rafraichir_historique()


if __name__ == "__main__":
    app = App()
    app.mainloop()