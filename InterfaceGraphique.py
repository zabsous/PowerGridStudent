import tkinter as tk
from tkinter import filedialog

from Terrain import Terrain, Case
from Reseau import Reseau

TAILLE_CASE = 30

# Mêmes couleurs que les figures du README
COULEURS = {
    Case.VIDE: "white",
    Case.OBSTACLE: "#f8cecc",
    Case.CLIENT: "#dae8fc",
    Case.ENTREE: "#d5e8d4",
}


class InterfaceGraphique:
    def __init__(self, fenetre):
        self.fenetre = fenetre
        self.fenetre.title("PowerGrid")
        self.terrain = Terrain()
        self.reseau = Reseau()

        # Zone de dessin à gauche
        self.canvas = tk.Canvas(fenetre, bg="white", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, padx=10, pady=10)

        # Boutons à droite
        menu = tk.Frame(fenetre)
        menu.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        tk.Button(menu, text="Ouvrir un terrain", command=self.ouvrir).pack(fill=tk.X)
        tk.Button(menu, text="Configuration automatique", command=self.configurer).pack(fill=tk.X, pady=10)
        tk.Button(menu, text="Effacer le réseau", command=self.effacer).pack(fill=tk.X)

        self.texte = tk.Label(menu, text="", justify=tk.LEFT)
        self.texte.pack(pady=20)

        self.charger("terrains/t1.txt")

    def charger(self, fichier):
        self.terrain = Terrain()
        self.terrain.charger(fichier)
        self.reseau = Reseau()
        self.canvas.config(width=self.terrain.largeur * TAILLE_CASE,
                           height=self.terrain.hauteur * TAILLE_CASE)
        self.dessiner()

    def ouvrir(self):
        fichier = filedialog.askopenfilename(initialdir="terrains")
        if fichier:
            self.charger(fichier)

    def configurer(self):
        self.reseau.configurer(self.terrain)
        self.dessiner()

    def effacer(self):
        self.reseau = Reseau()
        self.dessiner()

    def centre(self, coords):
        # Coordonnées en pixels du centre d'une case (ligne, colonne)
        ligne, colonne = coords
        return colonne * TAILLE_CASE + TAILLE_CASE // 2, ligne * TAILLE_CASE + TAILLE_CASE // 2

    def dessiner(self):
        self.canvas.delete("all")

        # Cases du terrain
        for ligne, l in enumerate(self.terrain.cases):
            for colonne, c in enumerate(l):
                x = colonne * TAILLE_CASE
                y = ligne * TAILLE_CASE
                self.canvas.create_rectangle(x, y, x + TAILLE_CASE, y + TAILLE_CASE,
                                             fill=COULEURS[c], outline="grey")

        # Arcs du réseau
        for n1, n2 in self.reseau.arcs:
            x1, y1 = self.centre(self.reseau.noeuds[n1])
            x2, y2 = self.centre(self.reseau.noeuds[n2])
            self.canvas.create_line(x1, y1, x2, y2, width=3)

        # Noeuds du réseau
        r = TAILLE_CASE // 3
        for n, coords in self.reseau.noeuds.items():
            x, y = self.centre(coords)
            couleur = "#ccff99"
            if n == self.reseau.noeud_entree:
                couleur = "green"
            elif self.terrain[coords[0]][coords[1]] == Case.OBSTACLE:
                couleur = "orange"
            self.canvas.create_oval(x - r, y - r, x + r, y + r, fill=couleur, width=2)

        self.afficher_resultat()

    def afficher_resultat(self):
        if len(self.reseau.noeuds) == 0:
            self.texte.config(text="Aucun réseau", fg="black")
        elif self.reseau.valider_reseau() and self.reseau.valider_distribution(self.terrain):
            cout = self.reseau.calculer_cout(self.terrain)
            self.texte.config(text="Réseau valide\nCout : {}M€".format(cout), fg="green")
        else:
            self.texte.config(text="Réseau non valide", fg="red")


if __name__ == "__main__":
    fenetre = tk.Tk()
    InterfaceGraphique(fenetre)
    fenetre.mainloop()
