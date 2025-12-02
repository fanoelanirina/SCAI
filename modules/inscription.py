import customtkinter as ctk
import cv2
import dlib
import numpy as np
import sqlite3
import tkinter as tk
from tkinter import messagebox
import json  # pour stocker le vecteur sous forme de texte


class InscriptionFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#1F1F1F")
        self.master = master

        # --- Initialisation des modèles Dlib ---
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        self.face_rec_model = dlib.face_recognition_model_v1("dlib_face_recognition_resnet_model_v1.dat")

        # Variable pour stocker le vecteur détecté
        self.face_vector = None

        # Initialisation de la DB
        self.init_db()

        # --- CONFIGURATION DE LA GRILLE PRINCIPALE ---
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- FRAME FORMULAIRE ---
        self.form_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#2B2B2B")
        self.form_frame.grid(row=1, column=1, padx=50, pady=50, sticky="nsew")
        self.form_frame.grid_columnconfigure(1, weight=1)

        self.create_form_widgets()

    def init_db(self):
        """Créer la table si elle n'existe pas"""
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT,
                prenom TEXT,
                email TEXT,
                age INTEGER,
                domicile TEXT,
                poste TEXT,
                face_vector TEXT
            )
        """)
        conn.commit()
        conn.close()

    def create_form_widgets(self):
        font_label = ctk.CTkFont(family="Roboto", size=16)
        font_entry = ctk.CTkFont(family="Roboto", size=14)

        # --- TITRE ---
        title_label = ctk.CTkLabel(
            self.form_frame,
            text="Formulaire d'Inscription",
            font=ctk.CTkFont(family="Roboto", size=28, weight="bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=(20, 40))

        # --- CHAMPS ---
        labels = ["Nom :", "Prénom :", "Email :", "Âge :", "Domicile :", "Poste :"]
        placeholders = [
            "Entrez le nom de famille",
            "Entrez le prénom",
            "exemple@domaine.com",
            "Entrez l'âge",
            "Ville ou adresse",
            "Poste occupé"
        ]

        self.entries = {}
        for i, (label_text, placeholder) in enumerate(zip(labels, placeholders), start=1):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=font_label)
            lbl.grid(row=i, column=0, padx=20, pady=10, sticky="w")

            entry = ctk.CTkEntry(
                self.form_frame,
                placeholder_text=placeholder,
                font=font_entry,
                width=400,
                height=35,
                corner_radius=10
            )
            entry.grid(row=i, column=1, padx=20, pady=10, sticky="ew")
            self.entries[label_text[:-2].lower()] = entry

        # --- BOUTONS ---
        facial_button = ctk.CTkButton(
            self.form_frame,
            text="Reconnaissance Faciale",
            command=self.lancer_reconnaissance,
            fg_color="#00B8AF",
            hover_color="#00D4C8",
            width=300,
            height=45,
            corner_radius=15,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        facial_button.grid(row=7, column=0, columnspan=2, pady=(30, 15))

        submit_button = ctk.CTkButton(
            self.form_frame,
            text="Valider l'Inscription",
            command=self.valider_inscription,
            fg_color="#008CFF",
            hover_color="#3399FF",
            width=300,
            height=45,
            corner_radius=15,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        submit_button.grid(row=8, column=0, columnspan=2, pady=(0, 30))

    def lancer_reconnaissance(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            messagebox.showerror("Erreur Webcam", "Impossible d'ouvrir la webcam.")
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.detector(gray, 1)

            display_frame = frame.copy()
            if len(faces) > 0:
                face = faces[0]
                x1, y1, x2, y2 = face.left(), face.top(), face.right(), face.bottom()
                cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                landmarks = self.predictor(gray, face)
                face_descriptor = self.face_rec_model.compute_face_descriptor(frame, landmarks)
                self.face_vector = np.array(face_descriptor)

                cv2.imshow('Reconnaissance Faciale', display_frame)
                cv2.waitKey(2000)
                break

            cv2.imshow('Reconnaissance Faciale', display_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

        if self.face_vector is not None:
            messagebox.showinfo("Succès", "✅ Visage détecté et enregistré en mémoire.")
            print("Vecteur du visage capturé :", self.face_vector)

    def valider_inscription(self):
        data = {k: v.get() for k, v in self.entries.items()}
        if not all(data.values()):
            messagebox.showwarning("Erreur", "Tous les champs doivent être remplis.")
            return
        if self.face_vector is None:
            messagebox.showwarning("Erreur", "Veuillez capturer un visage avant d'enregistrer.")
            return

        # Enregistrer dans SQLite
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("""
            INSERT INTO users (nom, prenom, email, age, domicile, poste, face_vector)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["nom"],
            data["prénom"],
            data["email"],
            int(data["âge"]),
            data["domicile"],
            data["poste"],
            json.dumps(self.face_vector.tolist())  # stocker comme texte JSON
        ))
        conn.commit()
        conn.close()

        messagebox.showinfo("Succès", "🎉 Inscription enregistrée dans la base de données !")


