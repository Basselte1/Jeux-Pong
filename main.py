from random import randint

from Demos.mmapfile_demo import offset
from kivy.app import App
from kivy.clock import Clock
from kivy.properties import NumericProperty, ReferenceListProperty, ObjectProperty
from kivy.uix.widget import Widget
from kivy.vector import Vector

# --- Jeu principal (contient balle + raquettes + logique) ---

class PongGame(Widget):
    # References ves les widgets(seront liées via le fichier .kv)
    ball = ObjectProperty(None)
    player1 = ObjectProperty(None)
    player2 = ObjectProperty(None)

    def serve_ball(self, vel=(4, 0)):
        # Placer la balle au centre et lui donner une vitesse initiale
        self.ball.center = self.center
        self.ball.velocity = vel

    def update(self, dt):
        # 1) Animer la balle (appelé ~60 fois par seconde)
        self.ball.move()

        # 2) Tester rebonds sur les raquettes
        self.player1.bounce_ball(self.ball)
        self.player2.bounce_ball(self.ball)

        # 3) Rebonds haut/bas (inverser l'axe Y si on sort de la zone verticale)
        if (self.ball.y < self.y) or (self.ball.top > self.top):
            self.ball.velocity_y *= -1

        # 4) Sortie à gauche -> point pour joueur 2, on remet en jeu vers la droite
        if self.ball.x < self.x:
            self.player2.score += 1
            self.serve_ball(vel=(4, 0))

        # 5) Sortie à droite -> point pour joueur 1, on remet en jeu vers la gauche
        if self.ball.right > self.width:
            self.player1.score += 1
            self.serve_ball(vel=(-4, 0))

    def on_touch_move(self, touch):
        # Déplacer player1 si on touche le 1er tiers gauche
        if touch.x < self.width / 3:
            self.player1.center_y = touch.y
        # Déplacer player2 si on touche le 1er tiers droit
        if touch.x > self.width - self.width / 3:
            self.player2.center_y = touch.y


# --- Balle ---
class PongBall(Widget):

    # Decompose la vitesse en deux proprietes scalaire
    velocity_x = NumericProperty(0)
    velocity_y = NumericProperty(0)
    # Les regrouper en une "ReferenceListProperty" (accès pratique en tuple)
    velocity = ReferenceListProperty(velocity_x, velocity_y)

    def move(self):
        # Déplacer la balle: nouvelle position = position + vitesse (vectorielle)
        self.pos = Vector(*self.velocity) + self.pos


#-- Raquette ---
class PongPaddle(Widget):
    score = NumericProperty(0)       #score de cette raquette (valeur observable)

    def bounce_ball(self, ball):
        # si la balle touche cette raquette...

        if self.collide_widget(ball):
            # Recuperate la vitesse actuelle de la balle
            vx, vy = ball.velocity
            # Calculer un "effet" selon l'endroit de l'impact (haut/bas de la raquette)
            # Si on touche au-dessus du centre -> offset positif (donc la balle "monte")
            offset = (ball.center_y - self.center_y) / (self.height / 2)
            # Inverser l'axe X (rebond horizontal), garder Y
            bounced = Vector(-1 * vx, vy)

            vel = bounced * 1.1 # Légère accélération à chaque contact (10% de plus)

            ball.velocity = vel.x, vel.y + offset  # Appliquer la nouvelle vitesse + l'offset pour varier l'angle


#  --- Application ---
class PongApp(App):
    def build(self):
        game = PongGame()                                #Creer la scene de jeu
        game.serve_ball()                                # Lancer la balle
        Clock.schedule_interval(game.update, 1.0 / 60.0) # Boucle d'animation (60 FPS)
        return game

# Point d'entrée
if __name__ == '__main__' :
    PongApp().run()