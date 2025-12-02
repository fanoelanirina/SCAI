import customtkinter as ctk
import cv2
import dlib
import numpy as np
import sqlite3
import json
from datetime import datetime
from tkinter import messagebox
import threading
from PIL import Image
import os

CONFIG_FILE = "config.json"

class PresenceFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#1F1F1F")
        self.master = master

        self.images_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

        # Détection faciale
        self.is_detecting = False
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        self.face_rec_model = dlib.face_recognition_model_v1("dlib_face_recognition_resnet_model_v1.dat")

        # Base de données
        self.init_db()
        self.utilisateurs = self.charger_utilisateurs()

        # Charger la dernière IP sauvegardée
        self.charger_derniere_ip()
        # Widgets principaux
        self.create_widgets()

        # Callback pour mise à jour de l'historique
        self.historique_callback = None

    def create_widgets(self):
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(expand=True, fill="both", padx=20, pady=20)

        # --- Titre avec image ---
        logo_path = os.path.join(self.images_path, "pres.png")
        logo_image = None
        if os.path.exists(logo_path):
            try:
                logo_pil = Image.open(logo_path).resize((40, 40), Image.LANCZOS)
                logo_image = ctk.CTkImage(logo_pil, size=(40, 40))
            except Exception as e:
                print("Erreur ouverture image titre :", e)

        title_label = ctk.CTkLabel(
            self.main_container,
            text="Reconnaissance de Présence",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#00B853",
            image=logo_image,
            compound="left",
            padx=10
        )
        title_label.pack(pady=(10, 30))
        
        # --- Champ IP ---
        self.ip_label = ctk.CTkLabel(
            self.main_container,
            text="Adresse IP du téléphone (ex: 192.168.1.10:8080):",
            font=ctk.CTkFont(size=16)
        )
        self.ip_label.pack(pady=(5, 5))

        self.ip_entry = ctk.CTkEntry(
            self.main_container,
            placeholder_text="192.168.1.10:8080",
            width=300
        )
        self.ip_entry.pack(pady=(0, 20))

        # --- Zone résultat ---
        self.result_container = ctk.CTkFrame(self.main_container, fg_color="#2B2B2B", corner_radius=15)
        self.result_container.pack(pady=20, fill="x", padx=50)

        self.status_label = ctk.CTkLabel(
            self.result_container,
            text="En attente de détection...",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="white"
        )
        self.status_label.pack(pady=(20, 10))

        self.info_textbox = ctk.CTkTextbox(
            self.result_container,
            height=200, width=500,
            font=ctk.CTkFont(size=14),
            fg_color="#343638", text_color="white", corner_radius=10
        )
        self.info_textbox.pack(pady=(0, 20), padx=20, fill="x")
        self.info_textbox.configure(state="disabled")

        # --- Bouton Détection ---
        self.detect_button = ctk.CTkButton(
            self.main_container,
            text="Démarrer la reconnaissance",
            command=self.lancer_thread_detection,
            fg_color="#00B853", hover_color="#005A2D",
            width=300, height=50, corner_radius=20,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.detect_button.pack(pady=30)

        # --- Zone vidéo (remplace logo) ---
        self.video_label = ctk.CTkLabel(self.main_container, text="", fg_color="black")
        self.video_label.pack(expand=True, pady=10)
    def charger_logo_grand(self):
        logo_path = os.path.join(self.images_path, "images.jfif")
        if os.path.exists(logo_path):
            try:
                logo_pil = self.make_image_background_transparent(logo_path)
                if logo_pil:
                    logo_resized = logo_pil.resize((120, 120), Image.LANCZOS)
                    self.logo_image = ctk.CTkImage(logo_resized, size=(150, 150))
                    self.logo_label.configure(image=self.logo_image)
            except Exception as e:
                print("Erreur ouverture logo :", e)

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
        except Exception as e:
            print(f"Erreur traitement image : {e}")
            return None

    # ---------------- DATABASE ----------------
    def init_db(self):
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS presences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                date_heure TEXT
            )
        """)
        conn.commit()
        conn.close()

    def charger_utilisateurs(self):
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT id, nom, prenom, email, age, domicile, poste, face_vector FROM users")
        rows = c.fetchall()
        conn.close()

        utilisateurs = []
        for row in rows:
            if row[7] is not None:
                face_vector = np.array(json.loads(row[7]))
                utilisateurs.append({
                    "id": row[0],
                    "nom": row[1],
                    "prenom": row[2],
                    "email": row[3],
                    "age": row[4],
                    "domicile": row[5],
                    "poste": row[6],
                    "face_vector": face_vector
                })
        return utilisateurs

    def rafraichir_utilisateurs(self):
        self.utilisateurs = self.charger_utilisateurs()

    # ---------------- RECONNAISSANCE ----------------
    def comparer_vecteurs(self, v1, v2, seuil=0.6):
        distance = np.linalg.norm(v1 - v2)
        return distance < seuil, distance

    def enregistrer_presence(self, user_id):
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        date_heure = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO presences (user_id, date_heure) VALUES (?, ?)", (user_id, date_heure))
        conn.commit()
        conn.close()
        return date_heure

    def lancer_thread_detection(self):
        if self.is_detecting:
            return
        self.is_detecting = True
        ip = self.ip_entry.get().strip()
        if ip:
            self.sauvegarder_derniere_ip(ip)
        
        self.status_label.configure(text="Détection en cours...", text_color="yellow")
        self.info_textbox.configure(state="normal")
        self.info_textbox.delete("1.0", "end")
        self.info_textbox.configure(state="disabled")
        self.detect_button.configure(state="disabled")
        threading.Thread(target=self._detection_loop, daemon=True).start()

    def _detection_loop(self):
            if not self.utilisateurs:
                self.after(0, lambda: messagebox.showwarning("Erreur", "Aucun utilisateur enregistré."))
                self.is_detecting = False
                self.after(0, lambda: self.detect_button.configure(state="normal"))
                return

            ip = self.ip_entry.get().strip()
            if not ip:
                self.after(0, lambda: messagebox.showwarning("Adresse IP manquante", "Veuillez entrer l'adresse IP du téléphone."))
                self.is_detecting = False
                self.after(0, lambda: self.detect_button.configure(state="normal"))
                return

            url = f"http://{ip}/video"
            cap = cv2.VideoCapture(url)
            if not cap.isOpened():
                self.after(0, lambda: messagebox.showerror("Erreur Caméra", f"Impossible de se connecter à {url}"))
                self.is_detecting = False
                self.after(0, lambda: self.detect_button.configure(state="normal"))
                return

            utilisateur_trouve = None
            frame_count = 0
            RESIZE_WIDTH = 480
            PROCESS_EVERY_N_FRAME = 5

            while self.is_detecting:
                ret, frame = cap.read()
                if not ret:
                    break

                h, w, _ = frame.shape
                ratio = RESIZE_WIDTH / w
                frame_resized = cv2.resize(frame, (RESIZE_WIDTH, int(h * ratio)))

                display_frame = frame_resized.copy()
                frame_count += 1

                if frame_count % PROCESS_EVERY_N_FRAME == 0:
                    gray = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2GRAY)
                    faces = self.detector(gray, 1)

                    if len(faces) > 0:
                        face = faces[0]
                        x1, y1, x2, y2 = face.left(), face.top(), face.right(), face.bottom()
                        landmarks = self.predictor(gray, face)
                        face_descriptor = self.face_rec_model.compute_face_descriptor(frame_resized, landmarks)
                        face_vector = np.array(face_descriptor)

                        meilleur_match = None
                        distance_minimale = 0.55
                        for utilisateur in self.utilisateurs:
                            distance = np.linalg.norm(face_vector - utilisateur["face_vector"])
                            if distance < distance_minimale:
                                distance_minimale = distance
                                meilleur_match = utilisateur

                        if meilleur_match:
                            utilisateur_trouve = meilleur_match
                            nom_complet = f"{utilisateur_trouve['prenom']} {utilisateur_trouve['nom']}"
                            cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                            cv2.putText(display_frame, nom_complet, (x1, y1 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                            # ✅ Stop la boucle après reconnaissance
                            self.is_detecting = False
                        else:
                            # ❌ Visage inconnu → continuer la boucle
                            cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                            cv2.putText(display_frame, "INCONNU", (x1, y1 - 10),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

                # --- Affichage permanent dans l’interface ---
                img_rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                img_pil = Image.fromarray(img_rgb)
                img_ctk = ctk.CTkImage(img_pil, size=(480, int(480 * h / w)))
                self.after(0, lambda img=img_ctk: self.video_label.configure(image=img))
                self.video_label.image = img_ctk

            cap.release()

            # --- Mise à jour interface après RECONNAISSANCE ---
            if utilisateur_trouve:
                date_heure = self.enregistrer_presence(utilisateur_trouve["id"])
                infos = (f"Nom : {utilisateur_trouve['nom']}\n"
                        f"Prénom : {utilisateur_trouve['prenom']}\n"
                        f"Email : {utilisateur_trouve['email']}\n"
                        f"Poste : {utilisateur_trouve['poste']}\n\n"
                        f"Date/Heure : {date_heure}")
                self.after(0, lambda: self.status_label.configure(text="✅ Présence enregistrée !", text_color="lightgreen"))
                self.after(0, lambda: self.update_info_textbox(infos))
                prenom = utilisateur_trouve['prenom']
                self.after(0, lambda: self.afficher_bienvenue(utilisateur_trouve,date_heure))
            else:
                self.after(0, lambda: self.status_label.configure(text="❌ Visage non reconnu.", text_color="red"))

            self.after(0, lambda: self.detect_button.configure(state="normal"))
            self.is_detecting = False

    
    def update_info_textbox(self, text):
        self.info_textbox.configure(state="normal")
        self.info_textbox.delete("1.0", "end")
        self.info_textbox.insert("1.0", text)
        self.info_textbox.configure(state="disabled")

    def afficher_bienvenue(self, utilisateur, date_heure):
        # Effacer les anciens widgets de la zone résultat
        for widget in self.result_container.winfo_children():
            widget.destroy()

        # Gros label Bienvenue
        bienvenue_label = ctk.CTkLabel(
            self.result_container,
            text=f"Bienvenue {utilisateur['prenom']} !!!",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#00FF88"
        )
        bienvenue_label.pack(pady=(20, 10))

        # Infos détaillées
        infos = (f"Nom : {utilisateur['nom']}\n"
                 f"Prénom : {utilisateur['prenom']}\n"
                 f"Email : {utilisateur['email']}\n"
                 f"Poste : {utilisateur['poste']}\n\n"
                 f"Date/Heure : {date_heure}")

        infos_label = ctk.CTkLabel(
            self.result_container,
            text=infos,
            font=ctk.CTkFont(size=18),
            justify="left",
            text_color="white"
        )
        infos_label.pack(pady=10)

    def charger_derniere_ip(self):
        """Charge la dernière IP depuis config.json si elle existe"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    derniere_ip = data.get("last_ip", "")
                    if derniere_ip:
                        self.ip_entry.insert(0, derniere_ip)
            except Exception as e:
                print("Erreur lecture config.json:", e)

    def sauvegarder_derniere_ip(self, ip):
        """Sauvegarde l’IP entrée dans config.json"""
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"last_ip": ip}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("Erreur écriture config.json:", e)