import customtkinter as ctk
import sqlite3
from tkinter import messagebox
import os
from PIL import Image

class ListeFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#1F1F1F")
        self.master = master

        # --- Titre avec logo ---
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", pady=(30, 15), padx=30)

        # Logo
        assets_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
        logo_path = os.path.join(assets_path, "user.png")
        if os.path.exists(logo_path):
            logo_pil = Image.open(logo_path).resize((50, 50), Image.LANCZOS)
            logo_image = ctk.CTkImage(logo_pil, size=(50, 50))
        else:
            logo_image = None
            print("⚠️ Logo 'user.png' non trouvé dans assets")

        logo_label = ctk.CTkLabel(header_frame, image=logo_image, text="", fg_color="transparent")
        logo_label.pack(side="left", padx=(0, 15), pady=5, anchor="center")

        title_label = ctk.CTkLabel(
            header_frame,
            text="Liste des utilisateurs inscrits",
            font=ctk.CTkFont(size=30, weight="bold", family="Roboto"),
            text_color="#1E88E5",
            fg_color="transparent",
            anchor="w",
            justify="left",
            padx=10,
            pady=5
        )
        title_label.pack(side="left", fill="x", pady=5, anchor="center")
        
        # --- Conteneur scrollable ---
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="#2B2B2B",
            corner_radius=15
        )
        self.scroll_frame.pack(padx=30, pady=20, fill="both", expand=True)

        # Charger l'image poubelle
        trash_path = os.path.join(assets_path, "trash.png")
        if os.path.exists(trash_path):
            self.trash_image = ctk.CTkImage(Image.open(trash_path).resize((28, 28)))
        else:
            self.trash_image = None
            print("⚠️ Image poubelle non trouvée dans assets")

        # Colonnes
        self.headers = ["Nom", "Prénom", "Email", "Âge", "Domicile", "Poste", "Supprimer"]
        for i in range(len(self.headers)):
            self.scroll_frame.grid_columnconfigure(i, weight=1)

        # En-têtes
        for col, header in enumerate(self.headers):
            lbl = ctk.CTkLabel(
                self.scroll_frame,
                text=header,
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color="#00D4C8"
            )
            lbl.grid(row=0, column=col, padx=15, pady=10, sticky="ew")

        # Ligne séparatrice
        separator = ctk.CTkFrame(self.scroll_frame, height=2, fg_color="#3A3A3A")
        separator.grid(row=1, column=0, columnspan=len(self.headers), sticky="ew", pady=5)

        # Charger les utilisateurs
        self.rafraichir_utilisateurs()

    def rafraichir_utilisateurs(self):
        try:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("""
                SELECT id, nom, prenom, email, age, domicile, poste
                FROM users
                ORDER BY nom ASC
            """)
            rows = c.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger la liste : {e}")
            return

        # Supprimer anciennes lignes (row >=2)
        for widget in self.scroll_frame.winfo_children():
            if int(widget.grid_info()["row"]) >= 2:
                widget.destroy()

        # Remplir le tableau
        for row_index, row in enumerate(rows, start=2):
            bg_color = "#343638" if row_index % 2 == 0 else "#2B2B2B"
            user_id = row[0]
            for col_index, value in enumerate(row[1:]):  # ignorer id
                lbl = ctk.CTkLabel(
                    self.scroll_frame,
                    text=str(value),
                    font=ctk.CTkFont(size=16),
                    text_color="white",
                    fg_color=bg_color
                )
                lbl.grid(row=row_index, column=col_index, padx=15, pady=5, sticky="ew")

            # Bouton supprimer
            if self.trash_image:
                del_btn = ctk.CTkButton(
                    self.scroll_frame,
                    image=self.trash_image,
                    text="",
                    width=40,
                    height=40,
                    fg_color="#B22222",
                    hover_color="#FF3333",
                    command=lambda uid=user_id: self.supprimer_utilisateur(uid)
                )
                del_btn.grid(row=row_index, column=len(self.headers)-1, padx=15, pady=5)

    def supprimer_utilisateur(self, user_id):
        if messagebox.askyesno("Confirmer la suppression", "Voulez-vous vraiment supprimer cet utilisateur ?"):
            try:
                conn = sqlite3.connect("users.db")
                c = conn.cursor()
                c.execute("DELETE FROM users WHERE id=?", (user_id,))
                conn.commit()
                conn.close()
                self.rafraichir_utilisateurs()
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de supprimer l'utilisateur : {e}")
