import customtkinter as ctk
from PIL import Image
import os

class AccueilFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="#2B2B2B")

        # ---- chemins ----
        self.assets_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
        self.images_path = self.assets_path 

        # ---- grille principale ----
        self.grid_rowconfigure(0, weight=0)  # ligne logo
        self.grid_rowconfigure(1, weight=1)  # ligne contenu principal -> prend tout l'espace
        self.grid_rowconfigure(2, weight=0)  # footer
        self.grid_columnconfigure(0, weight=1)

        # === LOGO en haut à droite ===
        self.logo_label = ctk.CTkLabel(self, text="", fg_color="transparent")
        self.logo_label.grid(row=0, column=0, sticky="ne", padx=30, pady=20)

        logo_path = os.path.join(self.images_path, "images.jfif")
        if os.path.exists(logo_path):
            try:
                logo_pil = self.make_image_background_transparent(logo_path)
                if logo_pil:
                    logo_resized = logo_pil.resize((120, 120), Image.LANCZOS)
                    self.logo_image = ctk.CTkImage(logo_resized, size=(120, 120))
                    self.logo_label.configure(image=self.logo_image)
            except Exception as e:
                print("Erreur ouverture logo :", e)
        else:
            print(f"⚠️ Logo non trouvé dans {self.images_path}")

        # === CONTENU HERO ===
        hero_content_frame = ctk.CTkFrame(self, fg_color="transparent")
        hero_content_frame.grid(row=1, column=0, sticky="nsew", padx=50, pady=10)

        # deux colonnes équilibrées
        hero_content_frame.grid_columnconfigure(0, weight=1, uniform="col")
        hero_content_frame.grid_columnconfigure(1, weight=1, uniform="col")
        hero_content_frame.grid_rowconfigure(0, weight=1)

        # ---- frame gauche ----
        left_frame = ctk.CTkFrame(hero_content_frame, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 30))

        # On configure la grille pour que la ligne des boutons prenne tout l'espace restant
        left_frame.grid_rowconfigure(0, weight=0) # Ligne du titre
        left_frame.grid_rowconfigure(1, weight=0) # Ligne du sous-titre
        left_frame.grid_rowconfigure(2, weight=1) # Ligne du conteneur des boutons, prend tout l'espace restant

        # On place les éléments avec grid
        self.title_label = ctk.CTkLabel(
            left_frame,
            text="Système de Gestion de Présence Intelligent",
            font=ctk.CTkFont(family="Roboto", size=44, weight="bold"),
            text_color="white",
            justify="left",
            anchor="w",
            wraplength=400
        )
        self.title_label.grid(row=0, column=0, sticky="nw", pady=(10, 10))

        self.subtitle_label = ctk.CTkLabel(
            left_frame,
            text="Simplicité, Sécurité, Efficacité.",
            font=ctk.CTkFont(family="Roboto", size=22),
            text_color="gray70",
            anchor="w"
        )
        self.subtitle_label.grid(row=1, column=0, sticky="nw", pady=(0, 20))


        # --- MODIFICATIONS ICI ---
        # Le bouton et le label sont supprimés.
        # Le conteneur de boutons est maintenant sur la ligne 2.
        buttons_container_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        buttons_container_frame.grid(row=2, column=0, sticky="nsew", pady=(20, 0))
        buttons_container_frame.grid_columnconfigure(0, weight=1, uniform="buttons_col")
        buttons_container_frame.grid_columnconfigure(1, weight=1, uniform="buttons_col")


        # Premier cadre : "Nouveau"
        new_user_frame = ctk.CTkFrame(
            buttons_container_frame,
            corner_radius=10,
            fg_color="#3B3B3B",
            width=350,    # largeur du cadre
            height=250    # hauteur du cadre
        )
        new_user_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 30), pady=20)

        new_user_label = ctk.CTkLabel(
            new_user_frame,
            text="Si vous êtes nouveau,\n veuillez vous inscrire.",
            font=ctk.CTkFont(family="Exo 2", size=22),  # police plus grande
            text_color="white",
            justify="center",
            wraplength=300  # plus grand wraplength
        )
        new_user_label.pack(expand=True, padx=20, pady=40)  # plus d'espace vertical

        register_button = ctk.CTkButton(
            new_user_frame,
            text="S'inscrire",
            font=ctk.CTkFont(family="Roboto", size=22, weight="bold"),
            fg_color="#00B8AF",
            hover_color="#008C82",
            width=200,   # largeur du bouton
            height=50,   # hauteur du bouton
            command=lambda: self.master.master.select_page("inscription", self.master.master.inscription_button)
        )
        register_button.pack(pady=(10, 40), padx=20)


        # Second cadre : "Existant"
        existing_user_frame = ctk.CTkFrame(
            buttons_container_frame,
            corner_radius=10,
            fg_color="#3B3B3B",
            width=350,
            height=250
        )
        existing_user_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=20)

        existing_user_label = ctk.CTkLabel(
            existing_user_frame,
            text="Vous êtes déjà un employé,\n veuillez passer à la présence.",
            font=ctk.CTkFont(family="Orbitron", size=22),
            text_color="white",
            justify="center",
            wraplength=300
        )
        existing_user_label.pack(expand=True, padx=20, pady=40)

        presence_button = ctk.CTkButton(
            existing_user_frame,
            text="Présence",
            font=ctk.CTkFont(family="Roboto", size=22, weight="bold"),
            fg_color="#009B3B",
            hover_color="#00924E",
            width=200,
            height=50,
            command=lambda: self.master.master.select_page("presence", self.master.master.presence_button)
        )
        presence_button.pack(pady=(10, 40), padx=20)

        # ---- frame droite (image tablette) ----
        right_frame = ctk.CTkFrame(hero_content_frame, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="nsew")
        right_frame.grid_rowconfigure(0, weight=1)

        self.tablet_label = ctk.CTkLabel(right_frame, text="", image=None, fg_color="transparent")
        self.tablet_label.pack(expand=True)

        img_path = os.path.join(self.images_path, "tablet_face_scan.png")
        if os.path.exists(img_path):
            try:
                self.tablet_pil_original = Image.open(img_path).convert("RGBA")
            except Exception as e:
                print("Erreur ouverture image :", e)
                self.tablet_pil_original = None
        else:
            print(f"Erreur: Image 'tablet_face_scan.png' non trouvée dans {self.images_path}")
            self.tablet_pil_original = None

        hero_content_frame.bind("<Configure>", self._on_hero_resize)

        # === FOOTER ===
        footer_frame = ctk.CTkFrame(self, fg_color="#1E1E1E", height=80, corner_radius=0)
        footer_frame.grid(row=2, column=0, sticky="ew")
        footer_frame.grid_columnconfigure(0, weight=1)
        footer_frame.grid_columnconfigure(1, weight=1)
        footer_frame.grid_columnconfigure(2, weight=1)

        # Texte gauche : Projet
        project_label = ctk.CTkLabel(
            footer_frame,
            text="© 2025 - Projet SCAI",
            font=ctk.CTkFont(family="Roboto", size=20),
            text_color="gray80"
        )
        project_label.grid(row=0, column=0, sticky="w", padx=20)

        # Icônes décoratives au centre
        icons_frame = ctk.CTkFrame(footer_frame, fg_color="transparent")
        icons_frame.grid(row=0, column=1)

        lock_path = os.path.join(self.images_path, "lock.png")
        sync_path = os.path.join(self.images_path, "sync.png")

        if os.path.exists(lock_path):
            lock_img = ctk.CTkImage(Image.open(lock_path).resize((24, 24), Image.LANCZOS))
            ctk.CTkLabel(icons_frame, text="", image=lock_img).pack(side="left", padx=10)
            self.lock_img_ref = lock_img

        if os.path.exists(sync_path):
            sync_img = ctk.CTkImage(Image.open(sync_path).resize((24, 24), Image.LANCZOS))
            ctk.CTkLabel(icons_frame, text="", image=sync_img).pack(side="left", padx=10)
            self.sync_img_ref = sync_img

        # Texte droite : Université
        uni_label = ctk.CTkLabel(
            footer_frame,
            text="Université ISPM",
            font=ctk.CTkFont(family="Roboto", size=20),
            text_color="gray80"
        )
        uni_label.grid(row=0, column=2, sticky="e", padx=20)

    def _on_hero_resize(self, event):
        width = max(200, event.width)
        new_wrap = max(220, int(width * 0.45))
        try:
            self.title_label.configure(wraplength=new_wrap)
        except Exception:
            pass

        if getattr(self, "tablet_pil_original", None) is not None:
            img_size = int(width * 0.35)
            img_size = max(180, min(img_size, 700))
            try:
                resized = self.tablet_pil_original.resize((img_size, img_size), Image.LANCZOS)
                new_ctk_image = ctk.CTkImage(resized, size=(img_size, img_size))
                self.tablet_label.configure(image=new_ctk_image)
                self.tablet_image_ref = new_ctk_image
            except Exception as e:
                print("Erreur redimension image :", e)

    @staticmethod
    def make_image_background_transparent(image_path):
        try:
            img = Image.open(image_path)
            img = img.convert("RGBA")
            datas = img.getdata()
            newData = []
            for item in datas:
                if item[0] < 15 and item[1] < 15 and item[2] < 15:
                    newData.append((255, 255, 255, 0))
                else:
                    newData.append(item)
            img.putdata(newData)
            return img
        except FileNotFoundError:
            print(f"Erreur : Le fichier image n'a pas été trouvé à l'adresse {image_path}")
            return None
        except Exception as e:
            print(f"Une erreur s'est produite lors du traitement de l'image : {e}")
            return None
