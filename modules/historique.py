import customtkinter as ctk
import sqlite3
from tkinter import messagebox
import os
from PIL import Image

class HistoriqueFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#1F1F1F")
        self.master = master

        # --- Titre ---
        title_label = ctk.CTkLabel(
            self,
            text="📋 Historique des Présences",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color="#00D45F"
        )
        title_label.pack(pady=(30, 10))

        # --- Conteneur scrollable ---
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="#2B2B2B",
            corner_radius=15
        )
        self.scroll_frame.pack(padx=30, pady=20, fill="both", expand=True)

        # Charger l'image poubelle
        assets_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
        trash_path = os.path.join(assets_path, "trash.png")  # remplace par le nom exact
        if os.path.exists(trash_path):
            self.trash_image = ctk.CTkImage(Image.open(trash_path).resize((24, 24)))
        else:
            self.trash_image = None
            print("⚠️ Image poubelle non trouvée dans assets")

        # Configuration des colonnes
        num_cols = 6  # maintenant 6 colonnes
        for i in range(num_cols):
            self.scroll_frame.grid_columnconfigure(i, weight=1)

        # En-têtes du tableau
        headers = ["Nom", "Prénom", "Poste", "Email", "Date & Heure", "Supprimer"]
        for col, header in enumerate(headers):
            lbl = ctk.CTkLabel(
                self.scroll_frame,
                text=header,
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color="#00D45F"
            )
            lbl.grid(row=0, column=col, padx=15, pady=10, sticky="ew")

        # Ligne de séparation
        separator = ctk.CTkFrame(self.scroll_frame, height=2, fg_color="#3A3A3A")
        separator.grid(row=1, column=0, columnspan=len(headers), sticky="ew", pady=5)

        # Charger les données
        self.rafraichir_historique()

    def rafraichir_historique(self):
        try:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("""
                SELECT p.id, u.nom, u.prenom, u.poste, u.email, p.date_heure
                FROM presences p
                JOIN users u ON p.user_id = u.id
                ORDER BY p.date_heure DESC
            """)
            rows = c.fetchall()
            conn.close()
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger l'historique : {e}")
            return

        # Supprimer les anciennes lignes
        for widget in self.scroll_frame.winfo_children():
            if int(widget.grid_info()["row"]) >= 2:
                widget.destroy()

        # Remplir le tableau
        for row_index, row in enumerate(rows, start=2):
            bg_color = "#343638" if row_index % 2 == 0 else "#2B2B2B"
            presence_id = row[0]  # id de la présence
            for col_index, value in enumerate(row[1:]):  # on ignore l'id pour l'affichage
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
                    command=lambda pid=presence_id: self.supprimer_presence(pid)
                )
                del_btn.grid(row=row_index, column=5, padx=15, pady=5)

    def supprimer_presence(self, presence_id):
        if messagebox.askyesno("Confirmer la suppression", "Voulez-vous vraiment supprimer cette présence ?"):
            try:
                conn = sqlite3.connect("users.db")
                c = conn.cursor()
                c.execute("DELETE FROM presences WHERE id=?", (presence_id,))
                conn.commit()
                conn.close()
                self.rafraichir_historique()
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de supprimer la présence : {e}")
