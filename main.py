import hashlib
import os
import subprocess
import sys
import threading
from kivy.config import Config
from kivy.utils import platform

if platform != 'android':
    Config.set('graphics', 'width', '460')
    Config.set('graphics', 'height', '700')
    Config.set('graphics', 'minimum_width', '400')
    Config.set('graphics', 'minimum_height', '580')

from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import BooleanProperty, ListProperty, NumericProperty, StringProperty
from kivy.uix.button import Button
from kivy.uix.screenmanager import Screen

Window.clearcolor = (0.059, 0.090, 0.165, 1)
if platform != 'android':
    Window.title = 'KeygenPro v1.1.0'


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath('.')
    return os.path.join(base_path, relative_path)


def get_hardware_id():
    if platform == 'android':
        try:
            from jnius import autoclass
            python_activity = autoclass('org.kivy.android.PythonActivity')
            secure = autoclass('android.provider.Settings$Secure')
            aid = secure.getString(python_activity.mActivity.getContentResolver(), secure.ANDROID_ID)
            if aid:
                return str(aid).strip()
        except Exception:
            pass
        return 'ANDROID_UNKNOWN'

    hwid = 'INCONNU'
    invalid_uuid = 'FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF'
    if sys.platform == 'win32':
        startup_info = subprocess.STARTUPINFO()
        startup_info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        no_win = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

        try:
            output = subprocess.check_output(
                ['wmic', 'csproduct', 'get', 'uuid'],
                stderr=subprocess.DEVNULL,
                startupinfo=startup_info,
                creationflags=no_win,
                timeout=3,
            ).decode('utf-8', errors='ignore').strip()
            lines = [line.strip() for line in output.splitlines() if line.strip()]
            if len(lines) > 1 and lines[1].upper() != invalid_uuid:
                hwid = lines[1]
        except Exception:
            pass

        if not hwid or hwid == 'INCONNU':
            try:
                output = subprocess.check_output(
                    [
                        'powershell',
                        '-NoProfile',
                        '-ExecutionPolicy',
                        'Bypass',
                        '-Command',
                        '(Get-CimInstance -Class Win32_ComputerSystemProduct).UUID',
                    ],
                    stderr=subprocess.DEVNULL,
                    startupinfo=startup_info,
                    creationflags=no_win,
                    timeout=4,
                ).decode('utf-8', errors='ignore').strip()
                if output and output.upper() != invalid_uuid:
                    hwid = output
            except Exception:
                pass

        if not hwid or hwid == 'INCONNU':
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Cryptography') as key:
                    machine_guid, _ = winreg.QueryValueEx(key, 'MachineGuid')
                    if machine_guid:
                        hwid = str(machine_guid).strip()
            except Exception:
                pass

    if not hwid or hwid == 'INCONNU':
        hwid = os.environ.get('COMPUTERNAME', 'DEFAULT_HWID')
    return hwid.strip()


MULTI_CLIENT_MODES = ('stock', 'restaurant', 'parcpro')


def generate_main_license(hwid, client_count, mode_type):
    clean_hwid = str(hwid or '').strip()
    if len(clean_hwid) < 3:
        return 'En attente du HWID...'
    try:
        count = max(0, min(50, int(client_count)))
    except Exception:
        count = 0
    calc_mode = 'stock' if mode_type in ('none', '', None) else mode_type
    if calc_mode not in MULTI_CLIENT_MODES:
        count = 0
    if calc_mode == 'dalteck':
        salted_id = f'dalteck_queue_{clean_hwid}_pro_key'
        return hashlib.sha256(salted_id.encode('utf-8')).hexdigest()
    suffix = 'rest_book_key' if calc_mode == 'restaurant' else 'acc_book_key'
    salted_id = f'pro_v2_{clean_hwid}_server_clients_{count}_{suffix}'
    return hashlib.sha256(salted_id.encode('utf-8')).hexdigest()


def generate_mobile_key(device_id):
    clean_id = str(device_id or '').strip()
    if len(clean_id) < 3:
        return "En attente de l'ID Mobile..."
    salt = f'magpro_mobile_v6_{clean_id}_secure_key'
    return hashlib.sha256(salt.encode('utf-8')).hexdigest()


def generate_mobile_parcpro_key(device_id):
    clean_id = str(device_id or '').strip()
    if len(clean_id) < 3:
        return "En attente de l'ID Mobile..."
    salt = f'magpro_mobile_v6_{clean_id}_secure_key'
    return hashlib.sha256(salt.encode('utf-8')).hexdigest()


def generate_mobile_resto_key(device_id):
    clean_id = str(device_id or '').strip()
    if len(clean_id) < 3:
        return "En attente de l'ID Mobile..."
    salt = f'magpro_resto_mobile_v6_{clean_id}_secure_key'
    return hashlib.sha256(salt.encode('utf-8')).hexdigest()


def generate_mobile_scale_key(device_id):
    clean_id = str(device_id or '').strip()
    if len(clean_id) < 3:
        return "En attente de l'ID Scale..."
    salt = f'magpro_scale_mobile_v7_secure_salt_{clean_id}'
    return hashlib.sha256(salt.encode('utf-8')).hexdigest()


def generate_feature_key(hwid, feature_code):
    clean_hwid = str(hwid or '').strip()
    clean_feat = str(feature_code or '').strip()
    if len(clean_hwid) < 3:
        return 'En attente du HWID...'
    if not clean_feat or clean_feat == 'none':
        return ''
    salt = f'magpro_feature_{clean_hwid}_{clean_feat}_secret_v1'
    return hashlib.sha256(salt.encode('utf-8')).hexdigest()


FEATURE_LABELS = {
    'fidelity': 'Fidélité',
    'serials': 'Série/Garantie',
    'live_display': 'Facture Live',
    'secondary_screen': 'Écran Promo',
    'promotions_tab': 'Promotions',
    'order_tracking': 'Suivi Cmds',
    'price_check': 'Vérif. Prix',
    'mobile_price_check': 'Vérif. Prix Mobile',
    'scale': 'Balance/Poids',
    'attendance': 'Pointage',
    'tv_display': 'Écran TV (Cmds)',
    'portal': 'Espace Client',
    'fleet_management': 'Gestion Flotte',
}


class ChoiceButton(Button):
    choice_id = StringProperty('')
    is_selected = BooleanProperty(False)
    base_bg = ListProperty([0.118, 0.161, 0.231, 1])
    active_bg = ListProperty([0.008, 0.518, 0.780, 1])
    border_idle = ListProperty([0.20, 0.255, 0.333, 1])
    border_active = ListProperty([0.22, 0.74, 0.97, 1])


class LoginScreen(Screen):
    pin_code = StringProperty('')
    _clear_pin_ev = None

    def on_pre_enter(self):
        if self._clear_pin_ev:
            self._clear_pin_ev.cancel()
            self._clear_pin_ev = None
        self.pin_code = ''
        if 'error_label' in self.ids:
            self.ids.error_label.text = ''

    def _clear_pin_cb(self, _dt):
        self._clear_pin_ev = None
        self.pin_code = ''

    def numpad_press(self, value):
        lbl = self.ids.error_label
        if self._clear_pin_ev:
            self._clear_pin_ev.cancel()
            self._clear_pin_ev = None
            self.pin_code = ''

        if value == 'C':
            self.pin_code = ''
            lbl.text = ''
        elif value == 'DEL':
            self.pin_code = self.pin_code[:-1]
            lbl.text = ''
        elif value == 'OK':
            if self.pin_code == '2022':
                self.pin_code = ''
                lbl.text = ''
                if self.manager:
                    self.manager.current = 'main'
                app = App.get_running_app()
                if app:
                    app.update_calculation()
            else:
                lbl.text = 'Code PIN incorrect !'
                self.pin_code = ''
        else:
            if len(self.pin_code) < 4:
                self.pin_code += str(value)
                lbl.text = ''
                if len(self.pin_code) == 4:
                    if self.pin_code == '2022':
                        self.numpad_press('OK')
                    else:
                        lbl.text = 'Code PIN incorrect !'
                        self._clear_pin_ev = Clock.schedule_once(self._clear_pin_cb, 0.15)


class MainScreen(Screen):
    pass


KV_CODE = """
<PinDot@Widget>:
    filled: False
    size_hint: None, None
    size: '22dp', '22dp'
    canvas:
        Color:
            rgba: (0.22, 0.74, 0.97, 1) if self.filled else (0.28, 0.33, 0.41, 1)
        Line:
            circle: (self.center_x, self.center_y, dp(9))
            width: 1.6
        Color:
            rgba: (0.22, 0.74, 0.97, 1) if self.filled else (0, 0, 0, 0)
        Ellipse:
            pos: self.center_x - dp(8), self.center_y - dp(8)
            size: dp(16), dp(16)

<SectionHeader@BoxLayout>:
    title_text: ''
    accent_color: (0.22, 0.74, 0.97, 1)
    size_hint_y: None
    height: '36dp'
    spacing: '8dp'
    padding: ['2dp', '6dp', '2dp', '2dp']
    Widget:
        size_hint_x: None
        width: '4dp'
        canvas.before:
            Color:
                rgba: root.accent_color
            RoundedRectangle:
                pos: self.pos
                size: self.size
                radius: [2,]
    Label:
        text: root.title_text
        markup: True
        font_size: '15sp'
        bold: True
        color: 0.95, 0.97, 1.0, 1
        halign: 'left'
        valign: 'middle'
        text_size: self.size

<ChoiceButton>:
    is_selected: app.selected_choice == self.choice_id
    markup: True
    halign: 'center'
    valign: 'middle'
    text_size: (max(0, self.width - dp(14)), max(0, self.height - dp(8)))
    font_size: '13.5sp'
    color: (1, 1, 1, 1) if self.is_selected else (0.88, 0.91, 0.95, 1)
    size_hint_y: None
    height: '56dp'
    background_normal: ''
    background_down: ''
    background_color: (0, 0, 0, 0)
    canvas.before:
        Color:
            rgba: root.active_bg if root.is_selected else root.base_bg
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [10,]
        Color:
            rgba: root.border_active if root.is_selected else root.border_idle
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 10)
            width: 1.5 if root.is_selected else 1.0

<NumButton@Button>:
    btn_bg: (0.118, 0.161, 0.231, 1)
    font_size: '22sp'
    bold: True
    background_normal: ''
    background_down: ''
    background_color: (0, 0, 0, 0)
    color: 0.97, 0.98, 1, 1
    canvas.before:
        Color:
            rgba: (0.20, 0.26, 0.36, 1) if self.state == 'down' else root.btn_bg
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [12,]
        Color:
            rgba: (0.25, 0.32, 0.42, 1)
        Line:
            rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
            width: 1

<LoginScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: ['24dp', '18dp', '24dp', '18dp']
        spacing: '12dp'
        canvas.before:
            Color:
                rgba: 0.059, 0.090, 0.165, 1
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: '72dp'
            spacing: '2dp'
            BoxLayout:
                size_hint_y: None
                height: '42dp'
                Widget:
                Label:
                    text: '[b][color=#FFFFFF]Keygen[/color][color=#38BDF8]Pro[/color][/b]'
                    markup: True
                    font_size: '26sp'
                    size_hint_x: None
                    width: self.texture_size[0] + dp(8)
                Label:
                    text: 'v1.1.0'
                    font_size: '13sp'
                    bold: True
                    color: 0.58, 0.64, 0.72, 1
                    size_hint_x: None
                    width: self.texture_size[0] + dp(6)
                    valign: 'bottom'
                    padding: [0, 0, 0, dp(6)]
                Widget:
            Label:
                text: 'AUTHENTIFICATION SÉCURISÉE'
                font_size: '12sp'
                bold: True
                color: 0.58, 0.64, 0.72, 1

        AnchorLayout:
            size_hint_y: None
            height: '66dp'
            canvas.before:
                Color:
                    rgba: 0.118, 0.161, 0.231, 1
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [14,]
                Color:
                    rgba: 0.20, 0.255, 0.333, 1
                Line:
                    rounded_rectangle: (self.x, self.y, self.width, self.height, 14)
                    width: 1.2
            BoxLayout:
                size_hint: None, None
                size: self.minimum_size
                spacing: '24dp'
                PinDot:
                    filled: len(root.pin_code) >= 1
                PinDot:
                    filled: len(root.pin_code) >= 2
                PinDot:
                    filled: len(root.pin_code) >= 3
                PinDot:
                    filled: len(root.pin_code) >= 4

        Label:
            id: error_label
            text: ''
            color: 0.97, 0.44, 0.44, 1
            font_size: '13.5sp'
            bold: True
            size_hint_y: None
            height: '22dp'

        GridLayout:
            cols: 3
            spacing: '10dp'
            size_hint_y: 1

            NumButton:
                text: '7'
                on_release: root.numpad_press('7')
            NumButton:
                text: '8'
                on_release: root.numpad_press('8')
            NumButton:
                text: '9'
                on_release: root.numpad_press('9')

            NumButton:
                text: '4'
                on_release: root.numpad_press('4')
            NumButton:
                text: '5'
                on_release: root.numpad_press('5')
            NumButton:
                text: '6'
                on_release: root.numpad_press('6')

            NumButton:
                text: '1'
                on_release: root.numpad_press('1')
            NumButton:
                text: '2'
                on_release: root.numpad_press('2')
            NumButton:
                text: '3'
                on_release: root.numpad_press('3')

            NumButton:
                text: 'C'
                btn_bg: (0.28, 0.11, 0.13, 1)
                color: 0.99, 0.65, 0.65, 1
                on_release: root.numpad_press('C')
            NumButton:
                text: '0'
                on_release: root.numpad_press('0')
            NumButton:
                text: 'OK'
                btn_bg: (0.02, 0.59, 0.41, 1)
                color: 1, 1, 1, 1
                on_release: root.numpad_press('OK')

<MainScreen>:
    BoxLayout:
        orientation: 'vertical'
        canvas.before:
            Color:
                rgba: 0.059, 0.090, 0.165, 1
            Rectangle:
                pos: self.pos
                size: self.size

        BoxLayout:
            size_hint_y: None
            height: '52dp'
            padding: ['14dp', '6dp']
            spacing: '8dp'
            canvas.before:
                Color:
                    rgba: 0.118, 0.161, 0.231, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
                Color:
                    rgba: 0.008, 0.518, 0.780, 1
                Rectangle:
                    pos: self.x, self.y
                    size: self.width, dp(2)
            BoxLayout:
                spacing: '8dp'
                Label:
                    text: '[b][color=#FFFFFF]Keygen[/color][color=#38BDF8]Pro[/color][/b]'
                    markup: True
                    font_size: '19sp'
                    size_hint_x: None
                    width: self.texture_size[0] + dp(4)
                    valign: 'middle'
                Label:
                    text: 'v1.1.0'
                    font_size: '12sp'
                    bold: True
                    color: 0.58, 0.64, 0.72, 1
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size
            Button:
                text: '[b]AUTO ID[/b]'
                markup: True
                size_hint_x: None
                width: '82dp'
                font_size: '12sp'
                background_normal: ''
                background_color: 0, 0, 0, 0
                color: 0.22, 0.74, 0.97, 1
                canvas.before:
                    Color:
                        rgba: 0.15, 0.22, 0.34, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [8,]
                on_release: app.reset_hwid()

        ScrollView:
            size_hint_y: 1
            do_scroll_x: False
            bar_width: '4dp'

            BoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                padding: '14dp'
                spacing: '10dp'

                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: '86dp'
                    padding: '10dp'
                    spacing: '6dp'
                    canvas.before:
                        Color:
                            rgba: 0.118, 0.161, 0.231, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [12,]
                        Color:
                            rgba: 0.20, 0.255, 0.333, 1
                        Line:
                            rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
                            width: 1
                    Label:
                        text: '[b]ID Matériel / Mobile :[/b]'
                        markup: True
                        color: 0.22, 0.74, 0.97, 1
                        font_size: '13sp'
                        size_hint_y: None
                        height: '20dp'
                        halign: 'left'
                        text_size: self.size
                    BoxLayout:
                        size_hint_y: None
                        height: '42dp'
                        spacing: '8dp'
                        TextInput:
                            id: hwid_input
                            hint_text: "Coller l'ID matériel ou mobile..."
                            hint_text_color: 0.45, 0.52, 0.62, 1
                            multiline: False
                            font_size: '14sp'
                            padding: ['10dp', '10dp']
                            background_normal: ''
                            background_active: ''
                            background_color: 0.059, 0.090, 0.165, 1
                            foreground_color: 0.20, 0.83, 0.60, 1
                            cursor_color: 0.22, 0.74, 0.97, 1
                            on_text: app.update_calculation()
                        Button:
                            text: '[b]COLLER[/b]'
                            markup: True
                            size_hint_x: None
                            width: '82dp'
                            font_size: '12.5sp'
                            background_normal: ''
                            background_color: 0, 0, 0, 0
                            color: 1, 1, 1, 1
                            canvas.before:
                                Color:
                                    rgba: 0.02, 0.59, 0.41, 1
                                RoundedRectangle:
                                    pos: self.pos
                                    size: self.size
                                    radius: [8,]
                            on_release: app.paste_hwid()

                SectionHeader:
                    title_text: '1. Logiciels (Base)'
                    accent_color: (0.22, 0.74, 0.97, 1)

                GridLayout:
                    cols: 2
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: '8dp'

                    ChoiceButton:
                        choice_id: 'mobile_scale'
                        active_bg: (0.49, 0.23, 0.93, 1)
                        border_active: (0.75, 0.52, 0.99, 1)
                        text: '[b]Mobile: Scale[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_mode('mobile_scale', 'mobile_scale')

                    ChoiceButton:
                        choice_id: 'mobile_resto'
                        active_bg: (0.49, 0.23, 0.93, 1)
                        border_active: (0.75, 0.52, 0.99, 1)
                        text: '[b]Mobile: Resto[/b]\\n[color=#34D399][b][15 000 DA][/b][/color]'
                        on_release: app.select_mode('mobile_resto', 'mobile_resto')

                    ChoiceButton:
                        choice_id: 'mobile'
                        active_bg: (0.49, 0.23, 0.93, 1)
                        border_active: (0.75, 0.52, 0.99, 1)
                        text: '[b]Mobile: Stock[/b]\\n[color=#34D399][b][20 000 DA][/b][/color]'
                        on_release: app.select_mode('mobile', 'mobile')

                    ChoiceButton:
                        choice_id: 'mobile_parcpro'
                        active_bg: (0.49, 0.23, 0.93, 1)
                        border_active: (0.75, 0.52, 0.99, 1)
                        text: '[b]Mobile: ParcPro[/b]\\n[color=#34D399][b][20 000 DA][/b][/color]'
                        on_release: app.select_mode('mobile_parcpro', 'mobile_parcpro')

                    ChoiceButton:
                        choice_id: 'stock'
                        text: '[b]PC: Stock[/b]\\n[color=#34D399][b][25 000 DA][/b][/color]'
                        on_release: app.select_mode('stock', 'main')

                    ChoiceButton:
                        choice_id: 'ticket'
                        text: '[b]PC: TicketPro[/b]\\n[color=#34D399][b][30 000 DA][/b][/color]'
                        on_release: app.select_mode('ticket', 'main')

                    ChoiceButton:
                        choice_id: 'restaurant'
                        text: '[b]PC: Resto[/b]\\n[color=#34D399][b][35 000 DA][/b][/color]'
                        on_release: app.select_mode('restaurant', 'main')

                    ChoiceButton:
                        choice_id: 'dalteck'
                        text: '[b]PC: DalTeckPro[/b]\\n[color=#34D399][b][40 000 DA][/b][/color]'
                        on_release: app.select_mode('dalteck', 'main')

                ChoiceButton:
                    choice_id: 'parcpro'
                    height: '52dp'
                    text: '[b]PC: ParcPro[/b]   [color=#34D399][b][40 000 DA][/b][/color]'
                    on_release: app.select_mode('parcpro', 'main')

                BoxLayout:
                    orientation: 'vertical'
                    size_hint_y: None
                    height: '86dp'
                    padding: '10dp'
                    spacing: '4dp'
                    opacity: 1.0 if (app.active_source == 'main' and app.current_mode in ['stock', 'restaurant', 'parcpro']) else 0.45
                    canvas.before:
                        Color:
                            rgba: 0.118, 0.161, 0.231, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [12,]
                        Color:
                            rgba: 0.20, 0.255, 0.333, 1
                        Line:
                            rounded_rectangle: (self.x, self.y, self.width, self.height, 12)
                            width: 1
                    BoxLayout:
                        size_hint_y: None
                        height: '26dp'
                        Label:
                            text: '[b]Postes Clients (PC) :[/b]'
                            markup: True
                            font_size: '13sp'
                            halign: 'left'
                            valign: 'middle'
                            text_size: self.size
                        Label:
                            text: '[color=#FACC15][b][20 000 DA / Poste][/b][/color]' if (app.active_source == 'main' and app.current_mode == 'parcpro') else '[color=#34D399][b][10 000 DA / Poste][/b][/color]'
                            markup: True
                            font_size: '12.5sp'
                            size_hint_x: None
                            width: '140dp'
                            halign: 'right'
                            valign: 'middle'
                            text_size: self.size
                    BoxLayout:
                        size_hint_y: None
                        height: '38dp'
                        spacing: '8dp'
                        Button:
                            text: '-'
                            bold: True
                            font_size: '18sp'
                            size_hint_x: None
                            width: '38dp'
                            disabled: not (app.active_source == 'main' and app.current_mode in ['stock', 'restaurant', 'parcpro'])
                            background_normal: ''
                            background_color: 0, 0, 0, 0
                            canvas.before:
                                Color:
                                    rgba: 0.20, 0.255, 0.333, 1
                                RoundedRectangle:
                                    pos: self.pos
                                    size: self.size
                                    radius: [8,]
                            on_release: app.step_clients(-1)
                        Slider:
                            id: client_slider
                            min: 0
                            max: 50
                            value: app.client_count
                            step: 1
                            disabled: not (app.active_source == 'main' and app.current_mode in ['stock', 'restaurant', 'parcpro'])
                            on_value: app.on_slider_change(int(self.value))
                        Button:
                            text: '+'
                            bold: True
                            font_size: '18sp'
                            size_hint_x: None
                            width: '38dp'
                            disabled: not (app.active_source == 'main' and app.current_mode in ['stock', 'restaurant', 'parcpro'])
                            background_normal: ''
                            background_color: 0, 0, 0, 0
                            canvas.before:
                                Color:
                                    rgba: 0.20, 0.255, 0.333, 1
                                RoundedRectangle:
                                    pos: self.pos
                                    size: self.size
                                    radius: [8,]
                            on_release: app.step_clients(1)
                        Label:
                            text: '[color=#FBBF24][b]{}[/b][/color]'.format(int(app.client_count))
                            markup: True
                            font_size: '16sp'
                            size_hint_x: None
                            width: '36dp'
                            halign: 'center'
                            valign: 'middle'

                SectionHeader:
                    title_text: '2. Options (Modules Complémentaires)'
                    accent_color: (0.96, 0.62, 0.04, 1)

                GridLayout:
                    cols: 2
                    size_hint_y: None
                    height: self.minimum_height
                    spacing: '8dp'

                    ChoiceButton:
                        choice_id: 'feat_fidelity'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Fidélité[/b]\\n[color=#34D399][b][5 000 DA][/b][/color]'
                        on_release: app.select_feature('fidelity')
                    ChoiceButton:
                        choice_id: 'feat_serials'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Série / Garantie[/b]\\n[color=#34D399][b][5 000 DA][/b][/color]'
                        on_release: app.select_feature('serials')
                    ChoiceButton:
                        choice_id: 'feat_live_display'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Facture Live[/b]\\n[color=#34D399][b][5 000 DA][/b][/color]'
                        on_release: app.select_feature('live_display')
                    ChoiceButton:
                        choice_id: 'feat_secondary_screen'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Écran Promo[/b]\\n[color=#34D399][b][5 000 DA][/b][/color]'
                        on_release: app.select_feature('secondary_screen')
                    ChoiceButton:
                        choice_id: 'feat_promotions_tab'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Promotions[/b]\\n[color=#34D399][b][5 000 DA][/b][/color]'
                        on_release: app.select_feature('promotions_tab')
                    ChoiceButton:
                        choice_id: 'feat_order_tracking'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Suivi Cmds[/b]\\n[color=#34D399][b][5 000 DA][/b][/color]'
                        on_release: app.select_feature('order_tracking')

                    ChoiceButton:
                        choice_id: 'feat_price_check'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Vérif. Prix (Borne)[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_feature('price_check')
                    ChoiceButton:
                        choice_id: 'feat_mobile_price_check'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Vérif. Prix Mobile[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_feature('mobile_price_check')
                    ChoiceButton:
                        choice_id: 'feat_scale'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Balance[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_feature('scale')
                    ChoiceButton:
                        choice_id: 'feat_attendance'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Pointage[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_feature('attendance')
                    ChoiceButton:
                        choice_id: 'feat_tv_display'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Écran TV (Cmds)[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_feature('tv_display')
                    ChoiceButton:
                        choice_id: 'feat_portal'
                        active_bg: (0.85, 0.47, 0.02, 1)
                        border_active: (0.98, 0.75, 0.14, 1)
                        text: '[b]Espace Client[/b]\\n[color=#34D399][b][10 000 DA][/b][/color]'
                        on_release: app.select_feature('portal')

                ChoiceButton:
                    choice_id: 'feat_fleet_management'
                    base_bg: (0.24, 0.10, 0.12, 1)
                    active_bg: (0.72, 0.11, 0.11, 1)
                    border_idle: (0.45, 0.18, 0.20, 1)
                    border_active: (0.99, 0.55, 0.55, 1)
                    height: '58dp'
                    text: '[b]Gestion Flotte (Livraison)[/b]   [color=#34D399][b][50 000 DA][/b][/color]'
                    on_release: app.select_feature('fleet_management')

                Label:
                    size_hint_y: None
                    height: '12dp'

        BoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: '124dp'
            padding: ['14dp', '10dp']
            spacing: '6dp'
            canvas.before:
                Color:
                    rgba: 0.118, 0.161, 0.231, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
                Color:
                    rgba: 0.20, 0.255, 0.333, 1
                Rectangle:
                    pos: self.x, self.top - dp(1)
                    size: self.width, dp(1)

            BoxLayout:
                size_hint_y: None
                height: '22dp'
                Label:
                    text: '[b]' + app.result_title + '[/b]'
                    markup: True
                    font_size: '13.5sp'
                    color: 0.58, 0.64, 0.72, 1
                    halign: 'left'
                    valign: 'middle'
                    text_size: self.size
                Label:
                    text: app.status_msg
                    font_size: '12sp'
                    bold: True
                    color: 0.20, 0.83, 0.60, 1
                    halign: 'right'
                    valign: 'middle'
                    text_size: self.size

            BoxLayout:
                size_hint_y: None
                height: '48dp'
                spacing: '8dp'
                TextInput:
                    id: result_box
                    text: app.generated_key
                    font_size: '14sp'
                    padding: ['10dp', '13dp']
                    readonly: True
                    background_normal: ''
                    background_active: ''
                    background_color: 0.059, 0.090, 0.165, 1
                    foreground_color: 0.98, 0.80, 0.08, 1
                    halign: 'center'
                    multiline: False
                Button:
                    id: copy_btn
                    text: '[b]' + app.copy_btn_text + '[/b]'
                    markup: True
                    size_hint_x: None
                    width: '96dp'
                    font_size: '13sp'
                    background_normal: ''
                    background_color: 0, 0, 0, 0
                    color: 1, 1, 1, 1
                    canvas.before:
                        Color:
                            rgba: (0.02, 0.59, 0.41, 1) if app.copy_btn_text != 'COPIER' else (0.008, 0.518, 0.780, 1)
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [8,]
                    on_release: app.copy_key()

ScreenManager:
    LoginScreen:
        name: 'login'
    MainScreen:
        name: 'main'
"""


class KeygenApp(App):
    generated_key = StringProperty('')
    result_title = StringProperty('Clé Logiciel PC (STOCK):')
    status_msg = StringProperty('Prêt.')
    current_mode = StringProperty('stock')
    client_count = NumericProperty(0)
    active_source = StringProperty('main')
    selected_feature = StringProperty('none')
    selected_choice = StringProperty('stock')
    copy_btn_text = StringProperty('COPIER')

    def build(self):
        ico_path = resource_path('app_icon2.ico')
        if os.path.exists(ico_path):
            self.icon = ico_path
        return Builder.load_string(KV_CODE)

    def on_start(self):
        Window.unbind(on_key_down=self._on_key_down)
        Window.bind(on_key_down=self._on_key_down)
        self._load_hwid_async()

    def _load_hwid_async(self):
        def worker():
            hwid = get_hardware_id()
            Clock.schedule_once(lambda _dt: self._apply_hwid(hwid), 0)

        threading.Thread(target=worker, daemon=True).start()

    def _apply_hwid(self, hwid):
        if not self.root:
            return
        main_screen = self.root.get_screen('main')
        if main_screen and 'hwid_input' in main_screen.ids:
            main_screen.ids.hwid_input.text = hwid
            self.update_calculation()

    def _on_key_down(self, window, key, scancode, codepoint, modifier):
        if not self.root or self.root.current != 'login':
            return False
        if modifier and ('ctrl' in modifier or 'alt' in modifier or 'super' in modifier):
            return False
        login_screen = self.root.get_screen('login')
        if key in (13, 271):
            login_screen.numpad_press('OK')
            return True
        if key == 8:
            login_screen.numpad_press('DEL')
            return True
        if key == 27:
            login_screen.numpad_press('C')
            return True
        if 256 <= key <= 265:
            login_screen.numpad_press(str(key - 256))
            return True
        if 48 <= key <= 57:
            login_screen.numpad_press(str(key - 48))
            return True
        if codepoint and codepoint.isdigit():
            login_screen.numpad_press(codepoint)
            return True
        return False

    def reset_hwid(self):
        self.status_msg = 'Détection ID...'
        self._load_hwid_async()

    def paste_hwid(self):
        try:
            content = Clipboard.paste()
            if content and content.strip():
                main_screen = self.root.get_screen('main')
                if main_screen:
                    main_screen.ids.hwid_input.text = content.strip()
                    self.status_msg = 'ID collé.'
                    self.update_calculation()
            else:
                self.status_msg = 'Presse-papiers vide.'
        except Exception:
            self.status_msg = 'Presse-papiers invalide.'

    def select_mode(self, mode_code, source_name):
        self.current_mode = mode_code
        self.active_source = source_name
        self.selected_feature = 'none'
        self.selected_choice = mode_code
        if mode_code not in MULTI_CLIENT_MODES:
            self.client_count = 0
        self.update_calculation()

    def select_feature(self, feature_code):
        self.selected_feature = feature_code
        self.active_source = 'feature'
        self.selected_choice = f'feat_{feature_code}'
        self.update_calculation()

    def on_slider_change(self, val):
        if self.active_source == 'main' and self.current_mode in MULTI_CLIENT_MODES:
            if int(self.client_count) != int(val):
                self.client_count = max(0, min(50, int(val)))
                self.update_calculation()

    def step_clients(self, delta):
        if self.active_source == 'main' and self.current_mode in MULTI_CLIENT_MODES:
            new_val = max(0, min(50, int(self.client_count) + delta))
            self.client_count = new_val
            self.update_calculation()

    def update_calculation(self, *args):
        try:
            if not self.root:
                return
            main_screen = self.root.get_screen('main')
            if not main_screen or 'hwid_input' not in main_screen.ids:
                return
            hwid = main_screen.ids.hwid_input.text.strip()
            key = ''

            if self.active_source == 'feature':
                key = generate_feature_key(hwid, self.selected_feature)
                display_name = FEATURE_LABELS.get(self.selected_feature, self.selected_feature)
                self.result_title = f'Option ({display_name}):'
            elif self.active_source == 'mobile_resto':
                key = generate_mobile_resto_key(hwid)
                self.result_title = 'Clé Mobile (Resto):'
            elif self.active_source == 'mobile_parcpro':
                key = generate_mobile_parcpro_key(hwid)
                self.result_title = 'Clé Mobile (ParcPro):'
            elif self.active_source == 'mobile':
                key = generate_mobile_key(hwid)
                self.result_title = 'Clé Mobile (Stock):'
            elif self.active_source == 'mobile_scale':
                key = generate_mobile_scale_key(hwid)
                self.result_title = 'Clé Mobile (Scale):'
            else:
                calc_mode = self.current_mode
                if calc_mode not in MULTI_CLIENT_MODES:
                    self.client_count = 0
                key = generate_main_license(hwid, self.client_count, calc_mode)
                if calc_mode == 'dalteck':
                    self.result_title = 'Licence PC (DALTECKPRO):'
                elif calc_mode == 'ticket':
                    self.result_title = 'Licence PC (TICKETPRO):'
                elif calc_mode == 'parcpro':
                    self.result_title = 'Licence PC (PARCPRO):'
                else:
                    self.result_title = f'Licence PC ({calc_mode.upper()}):'

            self.generated_key = key
            self.status_msg = 'En attente des données...' if 'attente' in key or not key else 'Clé prête.'
        except Exception:
            self.status_msg = 'Erreur de calcul.'

    def copy_key(self):
        if self.generated_key and 'attente' not in self.generated_key and 'Erreur' not in self.generated_key and 'invalide' not in self.generated_key:
            Clipboard.copy(self.generated_key)
            self.status_msg = 'Clé copiée !'
            self.copy_btn_text = 'COPIÉ !'
            Clock.unschedule(self._reset_copy_btn)
            Clock.schedule_once(self._reset_copy_btn, 1.2)
        else:
            self.status_msg = 'Clé invalide.'

    def _reset_copy_btn(self, *args):
        self.copy_btn_text = 'COPIER'


if __name__ == '__main__':
    try:
        KeygenApp().run()
    except Exception as e:
        print(f"L'application a rencontré une erreur: {e}")
