from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle
import json
import os


CIGARETTES = {
    "Parliament Agua Blue": 153.40,
    "Parlament Silver Blue": 153.40,
    "Parlament Soho Compact Blue": 134.60,
    "Parliament Soho Compact Silver": 134.60,
    "Parliament Soho Compact Mix": 134.60,
    "Parlament Super Slims": 142.60,
    "Parliament Super Slims Winter Fuse": 142.60,
    "Parliament Super Sims Fuse": 148.40,
    "Marlboro Red": 139.50,
    "Marlboro Touch": 139.50,
    "Marlboro Fine Touch": 139.50,
    "Marlboro Vista Garden Breeze": 124.70,
    "L&M Loft Blue": 127.40,
    "L&M Loft Mix": 127.40,
    "L&M Lounge Blue": 124.70,
    "L&M Loft Sea Blue": 127.40,
    "L&M Lounge Mix": 131.00,
    "Bond Street Red": 131.00,
    "Bond Street Blue": 131.00,
    "Bond Street Compact Blue": 131.00,
    "Bond Street Compact Silver": 131.00,
    "Bond Street Premium Mix": 134.00
}


class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.history = []
        self.load_history()
        self.create_layout()

    def create_layout(self):
        # Мягкий градиентный фон
        with self.canvas.before:
            Color(0.1, 0.1, 0.2, 1)  # Тёмно-серый
            self.rect = Rectangle(size=Window.size, pos=self.pos)
            self.bind(size=self._update_rect, pos=self._update_rect)

        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        # Заголовок и сумма
        self.total_label = Label(
            text=f"Общая сумма: {self.calculate_total():.2f} руб.",
            size_hint=(1, 0.1),
            font_size='20sp',
            color=(1, 1, 1, 1)
        )
        self.layout.add_widget(self.total_label)


        self.history_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        self.history_layout.bind(minimum_height=self.history_layout.setter('height'))
        scroll = ScrollView()
        scroll.add_widget(self.history_layout)
        self.layout.add_widget(scroll)


        button_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)
        add_button = Button(
            text='+',
            font_size='30sp',
            background_normal='',
            background_color=(0, 0.8, 0, 1)
        )
        add_button.rounded_rect = None
        with add_button.canvas.before:
            Color(0, 0.8, 0, 1)
            add_button.rounded_rect = RoundedRectangle(size=add_button.size, pos=add_button.pos, radius=[10])
        add_button.bind(size=self._update_button_rect, pos=self._update_button_rect)
        add_button.bind(on_press=self.switch_to_add)

        clear_button = Button(
            text='🗑 Очистить',
            font_size='20sp',
            background_normal='',
            background_color=(0.8, 0, 0, 1)
        )
        clear_button.rounded_rect = None
        with clear_button.canvas.before:
            Color(0.8, 0, 0, 1)
            clear_button.rounded_rect = RoundedRectangle(size=clear_button.size, pos=clear_button.pos, radius=[10])
        clear_button.bind(size=self._update_button_rect, pos=self._update_button_rect)
        clear_button.bind(on_press=self.show_clear_popup)

        button_layout.add_widget(add_button)
        button_layout.add_widget(clear_button)
        self.layout.add_widget(button_layout)

        self.add_widget(self.layout)
        self.update_history()

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _update_button_rect(self, instance, *args):
        if instance.rounded_rect:
            instance.rounded_rect.pos = instance.pos
            instance.rounded_rect.size = instance.size

    def switch_to_add(self, instance):
        self.manager.current = 'add'

    def show_clear_popup(self, instance):

        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        content.add_widget(Label(text='Очистить всю историю?'))


        button_layout = BoxLayout(spacing=10)
        confirm_button = Button(text='Да', size_hint=(0.5, 1))
        cancel_button = Button(text='Нет', size_hint=(0.5, 1))
        button_layout.add_widget(confirm_button)
        button_layout.add_widget(cancel_button)
        content.add_widget(button_layout)

        # Создание и открытие popup
        popup = Popup(
            title='Подтверждение',
            content=content,
            size_hint=(0.8, 0.4),
            auto_dismiss=False
        )


        confirm_button.bind(on_press=lambda x: self.clear_history(popup))
        cancel_button.bind(on_press=lambda x: popup.dismiss())


        popup.open()

    def clear_history(self, popup):
        self.history = []
        self.save_history()
        self.update_history()
        self.total_label.text = "Общая сумма: 0.00 руб."
        popup.dismiss()

    def calculate_total(self):
        return sum(record['amount'] for record in self.history)

    def update_history(self):
        self.history_layout.clear_widgets()
        for record in self.history:
            record_text = f"{record['cigarette']} - {record['packs']} пачек - {record['amount']:.2f} руб."
            label = Label(
                text=record_text,
                size_hint=(1, None),
                height=50,
                font_size='16sp',
                color=(1, 1, 1, 1)
            )
            self.history_layout.add_widget(label)
        self.total_label.text = f"Общая сумма: {self.calculate_total():.2f} руб."

    def load_history(self):
        if os.path.exists('sales_history.json'):
            try:
                with open('sales_history.json', 'r') as file:
                    self.history = json.load(file)
            except:
                self.history = []

    def save_history(self):
        with open('sales_history.json', 'w') as file:
            json.dump(self.history, file)


class AddScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.create_layout()

    def create_layout(self):

        with self.canvas.before:
            Color(0.1, 0.1, 0.2, 1)
            self.rect = Rectangle(size=Window.size, pos=self.pos)
            self.bind(size=self._update_rect, pos=self._update_rect)

        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=15)


        self.cigarette_spinner = Spinner(
            text='Выберите сигарету',
            values=list(CIGARETTES.keys()),
            font_size='18sp',
            background_color=(0.2, 0.2, 0.4, 1)
        )
        self.layout.add_widget(self.cigarette_spinner)


        self.packs_input = TextInput(
            hint_text='Количество пачек',
            input_filter='int',
            multiline=False,
            font_size='18sp',
            size_hint=(1, 0.2)
        )
        self.layout.add_widget(self.packs_input)


        button_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)
        save_button = Button(
            text='Сохранить',
            font_size='18sp',
            background_normal='',
            background_color=(0, 0.8, 0, 1)
        )
        save_button.rounded_rect = None
        with save_button.canvas.before:
            Color(0, 0.8, 0, 1)
            save_button.rounded_rect = RoundedRectangle(size=save_button.size, pos=save_button.pos, radius=[10])
        save_button.bind(size=self._update_button_rect, pos=self._update_button_rect)
        save_button.bind(on_press=self.save_record)

        back_button = Button(
            text='Назад',
            font_size='18sp',
            background_normal='',
            background_color=(0.5, 0.5, 0.5, 1)
        )
        back_button.rounded_rect = None
        with back_button.canvas.before:
            Color(0.5, 0.5, 0.5, 1)
            back_button.rounded_rect = RoundedRectangle(size=back_button.size, pos=back_button.pos, radius=[10])
        back_button.bind(size=self._update_button_rect, pos=self._update_button_rect)
        back_button.bind(on_press=self.switch_to_main)

        button_layout.add_widget(save_button)
        button_layout.add_widget(back_button)

        self.layout.add_widget(button_layout)
        self.add_widget(self.layout)

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _update_button_rect(self, instance, *args):
        if instance.rounded_rect:
            instance.rounded_rect.pos = instance.pos
            instance.rounded_rect.size = instance.size

    def save_record(self, instance):
        cigarette = self.cigarette_spinner.text
        packs_text = self.packs_input.text.strip()

        if cigarette not in CIGARETTES or not packs_text:
            return

        try:
            packs = int(packs_text)
            if packs <= 0:
                return
        except ValueError:
            return

        amount = CIGARETTES[cigarette] * packs
        record = {'cigarette': cigarette, 'packs': packs, 'amount': amount}

        main_screen = self.manager.get_screen('main')
        main_screen.history.append(record)
        main_screen.save_history()
        main_screen.update_history()

        self.packs_input.text = ''
        self.manager.current = 'main'

    def switch_to_main(self, instance):
        self.manager.current = 'main'


class CigaretteSalesApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(AddScreen(name='add'))
        return sm


if __name__ == '__main__':
    CigaretteSalesApp().run()