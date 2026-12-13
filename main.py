# -*- coding: utf-8 -*-
"""Gestion de travail et solde (KivyMD + SQLite)."""
import sqlite3
import sys
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.screenmanager import Screen, ScreenManager
#from kivymd.uix.screen import MDScreen
from kivymd.app import MDApp
from kivymd.uix.button import MDRoundFlatIconButton
from kivymd.uix.datatables import MDDataTable
from kivymd.uix.card import MDCard
from kivy.uix.layout import Layout
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.effects.scroll import ScrollEffect
from kivy.effects.dampedscroll import DampedScrollEffect
from kivy.effects.opacityscroll import OpacityScrollEffect


DB_NAME = "gest_compte.db"
DEFAULT_CODES = ["1975", "1004", "0410", "1075", "0475", "7575"]


def get_conn():
    return sqlite3.connect(DB_NAME)


def ensure_schema():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS motcle (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Clef TEXT UNIQUE
        )"""
    )
    cur.execute(
        """CREATE TABLE IF NOT EXISTS solde (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Mois TEXT,
            Annee INTEGER,
            Jdtravaille TEXT,
            Solde REAL,
            Date TEXT
        )"""
    )
    conn.commit()
    conn.close()


class Login(Screen):
    def quitter(self):
        MDApp.get_running_app().stop()
        sys.exit(0)

    def entrer(self):
        ensure_schema()
        code = self.valide.text.strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Clef FROM motcle WHERE Clef = ?", (code,))
        db_match = cur.fetchone()
        conn.close()

        if code in DEFAULT_CODES or db_match is not None:
            self.valide.text = ""
            self.manager.current = "acceuil"
        else:
            self.valide.text = ""
            self.valide.helper_text = "Code invalide (4 chiffres requis)"


class RegisterPage(Screen):
    def creer_code(self):
        ensure_schema()
        code = self.nouveau_code.text.strip()
        if len(code) != 4 or not code.isdigit():
            self.status_lbl.text = "Entrez exactement 4 chiffres."
            return
        conn = get_conn()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO motcle (Clef) VALUES (?)", (code,))
            conn.commit()
            self.nouveau_code.text = ""
            self.status_lbl.text = "Code enregistré avec succès."
            self.manager.current = "connect"
        except sqlite3.IntegrityError:
            self.status_lbl.text = "Ce code existe déjà."
        finally:
            conn.close()

    def retour(self):
        self.manager.current = "connect"

class AcceuilPage(Screen):

    def on_pre_enter(self, *args):
        self.afficher_total()
        self.afficher_jour()
        self.afficher_mois()
        self.afficher_de()

    def afficher_total(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Mois, Solde FROM solde")
        rows = cur.fetchall()
        conn.close()

        total = sum(float(r[1] or 0) for r in rows)
        self.mon_solde.text = f"Solde cumulé : {total:.2f} DA"
    def afficher_jour(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT SUM(CAST(Jdtravaille AS INTEGER)) FROM solde")
        total_jours = cur.fetchone()[0] or 0
       # rows = cur.fetchall()
        conn.close()

       # total_jours= sum((r[0] or 0) for r in rows)
        self.jours.text = f"Totale des jours : {total_jours: } Jours"
    
    def afficher_mois(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(DISTINCT Mois) FROM solde")
        nb_mois = cur.fetchone()[0]
        self.mois.text = f"Totale de mois : {nb_mois}"
    
    def afficher_de(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Mois, Solde FROM solde ORDER BY id DESC LIMIT 1")
        row = cur.fetchone()

        if row:
            self.dernier.text = f"Dernier mois : {row[0]} : {row[1]:.2f} DA"
        else:
            self.dernier.text = "Aucune donnée"
        
        
    def login(self):
            self.manager.current = "login"

    def exite(self):
             self.manager.current = "connect"

class GestionPage(Screen):
    def on_pre_enter(self, *args):
        self.afficher_total()
        self.afficher_jour()
        self.afficher_mois()
        self.afficher_de()

    def afficher_total(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Mois, Solde FROM solde")
        rows = cur.fetchall()
        conn.close()

        total = sum(float(r[1] or 0) for r in rows)
        self.mon_solde.text = f"Solde cumulé : {total:.2f} DA"
    
    def afficher_jour(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT SUM(CAST(Jdtravaille AS INTEGER)) FROM solde")
        total_jours = cur.fetchone()[0] or 0
       # rows = cur.fetchall()
        conn.close()

       # total_jours= sum((r[0] or 0) for r in rows)
        self.jours.text = f"Totale des jours : {total_jours: } Jours"
    
    def afficher_mois(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(DISTINCT Mois) FROM solde")
        nb_mois = cur.fetchone()[0] or 0
        self.moiss.text = f"Totale des mois : {nb_mois}"
    
    def afficher_de(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Mois, Solde FROM solde ORDER BY id DESC LIMIT 1")
        row = cur.fetchone()

        if row:
            self.dernier.text = f"Dernier mois : {row[0]} : {row[1]:.2f} DA"
        else:
            self.dernier.text = "Aucune donnée"
    def ajouter(self):
        self.manager.current = "ajouter"
    
    def mise_jour(self):
        self.manager.current = "mise_jr"

    def recherche(self):
        self.manager.current = "recherche"

    def supprimer(self):
        self.manager.current = "delete"

    def banque(self):
        self.manager.current = "banque"

    def affichage(self):
        self.manager.current = "afficheur"

    def sortir(self):
        self.manager.current = "acceuil"

class SuccesPage(Screen):
    def quitter(self):
        self.manager.current = "login"

class AjouterPage(Screen):
    def ajouter_db(self):
        ensure_schema()
        mois = self.mois_dtt.text.strip()
        anne = self.annee_.text.strip()
        jour_t = self.jour_dtt.text.strip()
        solde_ = self.solde_.text.strip()
        date_p= self.date_dpp.text.strip()
        try:
            solde = float(self.solde_.text.strip() or 0)
        except ValueError:
            solde = 0.0
        date_p = self.date_dpp.text.strip()

        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO solde
               (Mois, Annee, Jdtravaille, Solde, Date)
               VALUES (?, ?, ?, ?, ?)""",
            (mois, anne, jour_t, solde, date_p),
        )
        conn.commit()
        conn.close()
        
        
        
        
        self.lba_t.font_size = 24
        self.lba_t.text = f"Votre mois de {mois} est ajouté"
        #self.banque()
        self.suprimer()
    def annuler(self):
        self.suprimer()
    

    def quitter(self):
        self.suprimer()
        self.manager.current = "login"

    def suprimer(self):
        self.mois_dtt.text = ""
        self.annee_.text = ""
        self.jour_dtt.text = ""
        self.solde_.text = ""
        self.date_dpp.text = ""
    


class RecherchePage(Screen):
    def _remplir(self, row):
        self.mois_dtt.text = str(row[1] or "")
        self.annee_.text = str(row[2] or "")
        self.jour_dtt.text = str(row[3] or "")
        self.solde_.text = str(row[4] or "")
        self.date_dpp.text = str(row[5] or "")

    def recherche_id(self):
        val = self.reche_m.text.strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM solde WHERE id = ?", (val,))
        row = cur.fetchone()
        conn.close()
        if row:
            self._remplir(row)
            self.lba_t.text = f"Solde ID {val} : {row[1]}"

    def recherche_mois(self):
        mois = self.reche_m.text.strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM solde WHERE Mois = ?", (mois,))
        row = cur.fetchone()
        conn.close()
        if row:
            self._remplir(row)
            self.lba_t.text = f"Votre solde du mois de {mois}"

    def quitter(self):
        self.suprimer()
        self.manager.current = "login"

    def suprimer(self):
        self.lba_t.text = "Recherche par mois"
        self.reche_m.text = ""
        self.mois_dtt.text = ""
        self.annee_.text = ""
        self.jour_dtt.text = ""
        self.solde_.text = ""
        self.date_dpp.text = ""


class Mise_ajourPage(Screen):
    def miseajour(self):
        mois_rech = self.recher.text.strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            """UPDATE compte
               SET Mois=?, Annee=?, Jdtravaille=?, Solde=?,
                   Date
               WHERE Mois=?""",
            (
                self.mois_dtt.text.strip(),
                self.annee_.text.strip(),
                self.jour_dtt.text.strip(),
                float(self.solde_.text.strip() or 0),
                self.date_dpp.text.strip(),
                mois_rech,
            ),
        )
        conn.commit()
        conn.close()
        self.manager.current = "succes"

    def recherche(self):
        mois = self.recher.text.strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT * FROM solde WHERE Mois = ?", (mois,))
        row = cur.fetchone()
        conn.close()
        if row:
            self.mois_dtt.text = str(row[1] or "")
            self.annee_text = str(row[2] or "")
            self.jour_dtt.text = str(row[3] or "")
            self.solde_.text = str(row[4] or "")
            self.date_dpp.text = str(row[5] or "")
            

    def quitter(self):
        self.suprimer()
        self.manager.current = "login"

    def suprimer(self):
        self.recher.text = ""
        self.mois_dtt.text = ""
        self.annee_.text = ""
        self.jour_dtt.text = ""
        self.solde_.text = ""
        self.date_dpp.text = ""
        
class ResultatPage(Screen):
    def quitter(self):
        self.suprimer()
        self.manager.current = "login"
    def suprimer(self):
        self.recher.text = ""
        self.mois_dtt.text = ""
        self.annee_.text = ""
        self.jour_dtt.text = ""
        self.solde_.text = ""
        self.date_dpp.text = ""
        

class BanquePage(Screen):
    def affiche_ts(self):
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Mois, Solde, Jdtravaille FROM solde")
        rows = cur.fetchall()
        conn.close()
        total = sum(float(r[1] or 0) for r in rows)
        lignes = [f"~ Mois {r[0]} :  {r[1]} DA\n~ Jours : {r[2]}\n---------------------" for r in rows]
        lignes.append(f"@ Solde cumulé : \n  {total:.2f} DA")
        self.affiche_m.text = " \n".join(lignes)

    def affiche_pm(self):
        mois = self.affiche_s.text.strip()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT Mois, Solde FROM solde WHERE Mois = ?", (mois,))
        rows = cur.fetchall()
        conn.close()
        self.affiche_m.text = "\n".join(f"{r[0]} : {r[1]} DA" for r in rows) or "Aucun résultat"

    def quitter(self):
        self.supprimer()
        self.manager.current = "login"

    def supprimer(self):
        self.affiche_s.text = ""
        self.affiche_m.text = ""

class TotaleSolde(Screen):
    pass

class AfficheurPage(Screen):
    
    def on_pre_enter(self, *args):
        self.afficher()

    def afficher(self):
        self.aff_t.clear_widgets()
        table = MDDataTable(
            size_hint=(0.95, 0.72),
            pos_hint={"center_x": 0.5, "center_y": 0.58},
            use_pagination=True,
            rows_num=6,
            column_data=[
                ("ID", dp(16)),
                ("Mois", dp(30)),
                ("J. Annee", dp(24)),
                ("J. Traval", dp(24)),
                ("Solde (DA)", dp(28)),
                ("Date", dp(32))
            ],
            row_data=self.load_data(),
        )
        bt = MDRoundFlatIconButton(
            text="Quitter la page",
            md_bg_color="red",
            text_color="white",
            size_hint=(0.80, 0.06),
            pos_hint={"center_x": 0.5, "y": 0.08},
            on_release=lambda x: self.quitter(),
        )
        self.aff_t.add_widget(table)
        self.aff_t.add_widget(bt)

    def load_data(self):
        ensure_schema()
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute(
           "SELECT id, Mois, Annee, Jdtravaille, Solde, Date FROM solde"
         )
       #cursor.execute(
            #"SELECT id, Mois, Jdtravaille, Solde FROM compte"
      #  )
        data = cursor.fetchall()
        conn.close()
        return data

    def quitter(self):
        self.manager.current = "login"
        
class SupprimerPage(Screen):
    def supprimer_mois(self):
        cible = self.sup_champ.text.strip()
        if not cible:
            return
        conn = get_conn()
        cur = conn.cursor()
        if cible.isdigit():
            cur.execute("DELETE FROM solde WHERE id = ?", (int(cible),))
        else:
            cur.execute("DELETE FROM solde WHERE Mois = ?", (cible,))
        conn.commit()
        conn.close()
        self.sup_champ.text = ""
        self.sup_mois.text=""
        self.sup_mois.text="Votre mois est supprimer"
        self.manager.current = "succes"

    def quitter(self):
        self.manager.current = "login"


class WindowManager(ScreenManager):
    pass


class MyApp(MDApp):
   

    def build(self):

        self.theme_cls.primary_palette = "Indigo"
        ensure_schema()
        return Builder.load_file("solde.kv")
    #def on_start(self):
     #   self.banque()   # ta méthode, avec self.mon_solde.text = f"Total : {total:.2f} DA"
    
GestionPage()

if __name__ == "__main__":
    MyApp().run()
