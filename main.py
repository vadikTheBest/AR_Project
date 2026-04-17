from kivy.app import App
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.graphics import RenderContext, Color, BindTexture
from kivy.core.window import Window
import cv2
import numpy as np
from OpenGL.GL import *

class ARWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.capture = cv2.VideoCapture(0)
        if not self.capture.isOpened():
            raise Exception("Не удалось открыть камеру")

        ret, frame = self.capture.read()
        if ret:
            self.texture = Texture.create(size=(frame.shape[1], frame.shape[0]), colorfmt='bgr')
            self.texture.flip_vertical()
        else:
            raise Exception("Нет кадра с камеры")

        Clock.schedule_interval(self.update, 1.0 / 30.0)

        self.canvas = RenderContext()
        with self.canvas:
            BindTexture(source=self.texture)
            Color(1, 1, 1)

        self.model_vertices = np.array([
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],  # Перед
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]   # Зад
        ], dtype='float32')

    def update(self, dt):
        ret, frame = self.capture.read()
        if ret:
            frame = cv2.flip(frame, 0)
            buf = frame.tobytes()
            self.texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')
            self.canvas.ask_update()

    def on_draw(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glEnable(GL_DEPTH_TEST)
        glLoadIdentity()
        glTranslatef(0.0, 0.0, -3.0)
        glRotatef(45, 1, 1, 0)

        glBegin(GL_TRIANGLES)
        colors = [(1,0,0), (0,1,0), (0,0,1), (1,1,0), (1,0,1), (0,1,1)]
        for i in range(6):
            glColor3f(*colors[i])
            base = i * 4
            glVertex3fv(self.model_vertices[base])
            glVertex3fv(self.model_vertices[base+1])
            glVertex3fv(self.model_vertices[base+2])
            glVertex3fv(self.model_vertices[base])
            glVertex3fv(self.model_vertices[base+2])
            glVertex3fv(self.model_vertices[base+3])
        glEnd()
        glDisable(GL_DEPTH_TEST)

    def on_stop(self):
        self.capture.release()

class ARApp(App):
    def build(self):
        return ARWidget()

if __name__ == '__main__':
    ARApp().run()
