from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.behaviors import ButtonBehavior
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle, Line, Ellipse, Triangle
from kivy.utils import get_color_from_hex
from kivy.config import Config
from kivy.uix.screenmanager import Screen
from kivy.core.text import LabelBase
from kivy.clock import Clock
import math
import statistics
import cmath

# محاولة تحميل الخط بأمان
try:
    LabelBase.register(name='DotMatrix', fn_regular='dotmatrix.ttf')
except:
    LabelBase.register(name='DotMatrix', fn_regular='Roboto')

Config.set('graphics', 'multisamples', '0')
Window.clearcolor = get_color_from_hex('#2C2C2E') 

STATE = {
    'mode': 'COMP', 
    'shift_active': False,
    'alpha_active': False,
    'angle_mode': 'DEG',
    'memory': 0,
    'stat_data': [],
    'const_index': 0,
    'constants_list': [
        ("c (Speed of Light)", 299792458),
        ("g (Gravity)", 9.80665),
        ("h (Planck)", 6.62607015e-34),
        ("Na (Avogadro)", 6.02214076e23),
        ("e (Elec Charge)", 1.602176634e-19),
        ("k (Boltzmann)", 1.380649e-23),
        ("Me (Mass Electron)", 9.1093837e-31),
        ("Mp (Mass Proton)", 1.67262192e-27),
        ("R (Gas Const)", 8.314462618),
        ("F (Faraday)", 96485.332),
    ],
    'history': [], 
    'history_index': -1,
    'complex_mode': False,
}

class BaseCalcButton(ButtonBehavior, BoxLayout):
    def __init__(self, text='', bg_color='#F0F0F0', text_color='#000000', font_size='18sp', radius=[10], is_circle=False, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = get_color_from_hex(bg_color)
        self.is_circle = is_circle
        self.radius_val = radius
        
        self.lbl = Label(text=text, font_size=font_size, color=get_color_from_hex(text_color), bold=True, halign='center', valign='middle')
        self.lbl.bind(size=self.lbl.setter('text_size'))
        self.add_widget(self.lbl)
        
        with self.canvas.before:
            self.color_inst = Color(*self.bg_color)
            if self.is_circle:
                self.shape = Ellipse(pos=self.pos, size=self.size)
            else:
                self.shape = RoundedRectangle(pos=self.pos, size=self.size, radius=self.radius_val)
            
            Color(0, 0, 0, 0.15)
            if self.is_circle:
                self.shadow = Line(circle=(self.center_x, self.center_y, min(self.width, self.height)/2), width=1)
            else:
                self.shadow = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, *self.radius_val), width=1)

        self.bind(pos=self.update_graphics, size=self.update_graphics)

    def update_graphics(self, *args):
        if self.is_circle:
            diameter = min(self.width, self.height)
            x = self.x + (self.width - diameter) / 2
            y = self.y + (self.height - diameter) / 2
            self.shape.pos = (x, y)
            self.shape.size = (diameter, diameter)
            self.shadow.circle = (self.center_x, self.center_y, diameter/2)
        else:
            self.shape.pos = self.pos
            self.shape.size = self.size
            self.shadow.rounded_rectangle = (self.x, self.y, self.width, self.height, *self.radius_val)

    def set_text(self, text):
        self.lbl.text = text
        
    def set_bg(self, hex_color):
        self.color_inst.rgba = get_color_from_hex(hex_color)


class ReplayButton(BaseCalcButton):
    __events__ = ('on_replay',)

    def __init__(self, **kwargs):
        super().__init__(text='REPLAY', bg_color='#6B5B7B', text_color='#FFFFFF', font_size='10sp', is_circle=True, **kwargs)
        
        with self.canvas.after:
            Color(0.9, 0.9, 0.9, 0.8)
            self.tri_up = Triangle(points=[0,0, 0,0, 0,0])
            self.tri_down = Triangle(points=[0,0, 0,0, 0,0])
            self.tri_left = Triangle(points=[0,0, 0,0, 0,0])
            self.tri_right = Triangle(points=[0,0, 0,0, 0,0])

        self.bind(pos=self.update_arrows, size=self.update_arrows)

    def update_arrows(self, *args):
        cx, cy = self.center_x, self.center_y
        r = min(self.width, self.height) / 2
        s = 10 
        
        self.tri_up.points = [cx, cy + r - 2, cx - s, cy + r - s - 2, cx + s, cy + r - s - 2]
        self.tri_down.points = [cx, cy - r + 2, cx - s, cy - r + s + 2, cx + s, cy - r + s + 2]
        self.tri_left.points = [cx - r + 2, cy, cx - r + s + 2, cy - s, cx - r + s + 2, cy + s]
        self.tri_right.points = [cx + r - 2, cy, cx + r - s - 2, cy - s, cx + r - s - 2, cy + s]

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            dx = touch.x - self.center_x
            dy = touch.y - self.center_y
            if abs(dx) > abs(dy):
                self.dispatch('on_replay', 'right' if dx > 0 else 'left')
            else:
                self.dispatch('on_replay', 'up' if dy > 0 else 'down')
            return True
        return super().on_touch_down(touch)

    def on_replay(self, direction):
        pass


class SinglePieceLCD(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self.draw_screen, size=self.draw_screen)

    def draw_screen(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(0.82, 0.85, 0.82, 1) 
            RoundedRectangle(pos=self.pos, size=self.size, radius=[3])
            
            Color(0.75, 0.78, 0.75, 0.8)
            for x in range(int(self.x)+5, int(self.right)-5, 6):
                for y in range(int(self.y)+5, int(self.top)-5, 6):
                    Ellipse(pos=(x, y), size=(1.5, 1.5))
            
            Color(0.1, 0.1, 0.1, 1)
            Line(rounded_rectangle=(self.x, self.y, self.width, self.height, 3), width=2)


class CasioBody(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        self.main_box = BoxLayout(orientation='vertical', padding=12, spacing=6)
        with self.main_box.canvas.before:
            Color(0.4, 0.4, 0.4, 1) 
            self.body_rect = RoundedRectangle(pos=self.main_box.pos, size=self.main_box.size, radius=[25])
            Color(0.7, 0.7, 0.7, 1) 
            self.inner_rect = RoundedRectangle(pos=(self.main_box.x+5, self.main_box.y+5), size=(self.main_box.width-10, self.main_box.height-10), radius=[20])
        self.main_box.bind(pos=self.update_body, size=self.update_body)

        top_section = BoxLayout(orientation='vertical', size_hint=(1, 0.22))
        
        brand_box = BoxLayout(size_hint=(1, 0.15))
        brand_box.add_widget(Label(text='CASIO', font_size='14sp', bold=True, color=(0.1,0.1,0.1,1), halign='left'))
        brand_box.add_widget(Label(text='fx-570ES PLUS', font_size='10sp', bold=True, color=(0.1,0.1,0.1,1), halign='right'))
        top_section.add_widget(brand_box)

        screen_box = SinglePieceLCD(size_hint=(1, 0.85))
        
        self.mode_indicator = Label(text='D', font_size='12sp', bold=True, color=(0,0,0,1), font_name='DotMatrix', pos_hint={'x': 0.05, 'top': 0.95}, size_hint=(None, None), size=(30, 30))
        screen_box.add_widget(self.mode_indicator)
        
        self.stat_const_indicator = Label(text='', font_size='10sp', bold=True, color=(0,0,0,1), font_name='DotMatrix', pos_hint={'center_x': 0.5, 'top': 0.95}, size_hint=(None, None), size=(100, 30))
        screen_box.add_widget(self.stat_const_indicator)

        self.math_label = Label(text='Math', font_size='10sp', color=(0,0,0,1), font_name='DotMatrix', pos_hint={'right': 0.95, 'top': 0.95}, size_hint=(None, None), size=(50, 30))
        screen_box.add_widget(self.math_label)

        self.expression_label = Label(text='', font_size='14sp', color=(0,0,0,1), font_name='DotMatrix', halign='right', valign='top', pos_hint={'center_x': 0.5, 'top': 0.75}, size_hint=(0.9, 0.3))
        self.expression_label.bind(size=self.expression_label.setter('text_size'))
        screen_box.add_widget(self.expression_label)
        
        self.result_label = Label(text='0', font_size='36sp', color=(0,0,0,1), font_name='DotMatrix', halign='right', valign='middle', pos_hint={'center_x': 0.5, 'y': 0.05}, size_hint=(0.9, 0.4))
        self.result_label.bind(size=self.result_label.setter('text_size'))
        screen_box.add_widget(self.result_label)
        
        top_section.add_widget(screen_box)
        self.main_box.add_widget(top_section)

        top_row = BoxLayout(size_hint=(1, 0.12), spacing=10)
        
        self.btn_shift = BaseCalcButton(text='SHIFT', bg_color='#8A7A9A', text_color='#D99B2B', font_size='9sp', is_circle=True)
        self.btn_shift.bind(on_release=self.toggle_shift)
        
        self.btn_alpha = BaseCalcButton(text='ALPHA', bg_color='#8A7A9A', text_color='#C75C5C', font_size='9sp', is_circle=True)
        self.btn_alpha.bind(on_release=self.toggle_alpha)
        
        self.btn_replay = ReplayButton()
        self.btn_replay.bind(on_replay=self.replay_navigation)
        
        self.btn_mode = BaseCalcButton(text='MODE', bg_color='#8A7A9A', text_color='#FFFFFF', font_size='9sp', is_circle=True)
        self.btn_mode.bind(on_release=self.change_mode)
        
        self.btn_on = BaseCalcButton(text='ON', bg_color='#8A7A9A', text_color='#FFFFFF', font_size='9sp', is_circle=True)
        self.btn_on.bind(on_release=self.close_app)
        
        self.btn_shift.size_hint_x = 0.8
        self.btn_alpha.size_hint_x = 0.8
        self.btn_replay.size_hint_x = 1.4 
        self.btn_mode.size_hint_x = 0.8
        self.btn_on.size_hint_x = 0.8
        
        top_row.add_widget(self.btn_shift)
        top_row.add_widget(self.btn_alpha)
        top_row.add_widget(self.btn_replay)
        top_row.add_widget(self.btn_mode)
        top_row.add_widget(self.btn_on)
        
        self.main_box.add_widget(top_row)

        self.sci_grid = GridLayout(cols=5, spacing=4, size_hint=(1, 0.36))
        
        self.sci_buttons_data = [
            ('CALC', 'SOLVE', 'C', '#222222'), ('Int', 'dx', 'int(', '#222222'), ('1/x', 'x!', '**(-1)', '#222222'), 
            ('log', '10^x', 'log10(', '#222222'), ('ln', 'e^x', 'log(', '#222222'),
            
            ('x^2', 'x^3', '**2', '#222222'), ('x^3', 'x^-1', '**3', '#222222'), ('sqrt', 'cbrt', 'sqrt(', '#222222'), 
            ('x^y', 'yroot', '**', '#222222'), ('(', ')', '(', '#222222'),
            
            ('sin', 'sin-1', 'sin(', '#222222'), ('cos', 'cos-1', 'cos(', '#222222'), ('tan', 'tan-1', 'tan(', '#222222'), 
            (')', 'Abs', ')', '#222222'), ('S<->D', 'S<->D', 'S2D', '#222222'),
            
            ('(-)', '(-)', '-', '#222222'), ('deg', 'rad', 'deg', '#222222'), ('hyp', 'hyp', 'hyp', '#222222'), 
            ('pi', 'e', 'pi', '#222222'), ('e', 'pi', 'e', '#222222'),
            
            ('RCL', 'STO', 'RCL', '#222222'), ('ENG', 'ENG', 'ENG', '#222222'), ('M+', 'DT', 'M+', '#222222'), 
            ('STAT', 'CMPLX', 'STAT', '#222222'), ('OFF', 'OFF', 'OFF', '#222222'),
        ]
        
        self.sci_buttons_list = []
        for text, shift_text, val, bg in self.sci_buttons_data:
            btn = BaseCalcButton(text=text, bg_color=bg, text_color='#FFFFFF', font_size='11sp', radius=[5])
            btn.val = val
            btn.shift_text = shift_text
            btn.bind(on_release=self.on_button_press)
            self.sci_grid.add_widget(btn)
            self.sci_buttons_list.append(btn)
            
        self.main_box.add_widget(self.sci_grid)

        num_grid = GridLayout(cols=5, spacing=5, size_hint=(1, 0.32))
        
        num_buttons = [
            ('7', '7', '#FFFFFF', '#000000'), ('8', '8', '#FFFFFF', '#000000'), ('9', '9', '#FFFFFF', '#000000'), 
            ('DEL', 'DEL', '#E87B3A', '#FFFFFF'), ('AC', 'AC', '#E87B3A', '#FFFFFF'),
            
            ('4', '4', '#FFFFFF', '#000000'), ('5', '5', '#FFFFFF', '#000000'), ('6', '6', '#FFFFFF', '#000000'), 
            ('X', '*', '#FFFFFF', '#000000'), ('/', '/', '#FFFFFF', '#000000'),
            
            ('1', '1', '#FFFFFF', '#000000'), ('2', '2', '#FFFFFF', '#000000'), ('3', '3', '#FFFFFF', '#000000'), 
            ('+', '+', '#FFFFFF', '#000000'), ('-', '-', '#FFFFFF', '#000000'),
            
            ('0', '0', '#FFFFFF', '#000000'), ('.', '.', '#FFFFFF', '#000000'), ('E', 'E', '#FFFFFF', '#000000'), 
            ('Ans', 'Ans', '#FFFFFF', '#000000'), ('=', '=', '#FFFFFF', '#000000'),
        ]
        
        for text, val, bg, txt_col in num_buttons:
            btn = BaseCalcButton(text=text, bg_color=bg, text_color=txt_col, font_size='20sp', radius=[20])
            btn.val = val
            btn.bind(on_release=self.on_button_press)
            num_grid.add_widget(btn)
            
        self.main_box.add_widget(num_grid)
        self.add_widget(self.main_box)

        self.current_input = ''
        self.cursor_pos = 0
        self.last_ans = 0
        self.cursor_visible = True
        
        Clock.schedule_once(self.start_blink, 1)

    def start_blink(self, dt):
        Clock.schedule_interval(self.blink_cursor, 0.5)

    def update_body(self, instance, value):
        self.body_rect.pos = instance.pos
        self.body_rect.size = instance.size
        self.inner_rect.pos = (instance.x+5, instance.y+5)
        self.inner_rect.size = (instance.width-10, instance.height-10)

    def close_app(self, instance):
        App.get_running_app().stop()

    def blink_cursor(self, dt):
        self.cursor_visible = not self.cursor_visible
        self.update_display()

    def replay_navigation(self, instance, direction):
        if STATE['mode'] == 'CONST':
            if direction == 'down': 
                STATE['const_index'] = (STATE['const_index'] + 1) % len(STATE['constants_list'])
                self.show_constant()
            elif direction == 'up': 
                STATE['const_index'] = (STATE['const_index'] - 1) % len(STATE['constants_list'])
                self.show_constant()
            return

        if STATE['mode'] == 'COMP':
            if direction == 'left':
                if self.cursor_pos > 0:
                    self.cursor_pos -= 1
                    self.update_display()
            elif direction == 'right':
                if self.cursor_pos < len(self.current_input):
                    self.cursor_pos += 1
                    self.update_display()
            elif direction == 'up':
                if STATE['history']:
                    if STATE['history_index'] < len(STATE['history']) - 1:
                        STATE['history_index'] += 1
                    self.current_input = STATE['history'][STATE['history_index']]
                    self.cursor_pos = len(self.current_input)
                    self.update_display()
            elif direction == 'down':
                if STATE['history'] and STATE['history_index'] > 0:
                    STATE['history_index'] -= 1
                    self.current_input = STATE['history'][STATE['history_index']]
                elif STATE['history_index'] == 0:
                    STATE['history_index'] = -1
                    self.current_input = ''
                self.cursor_pos = len(self.current_input)
                self.update_display()

    def change_mode(self, instance):
        modes = ['COMP', 'STAT', 'CONST']
        current_idx = modes.index(STATE['mode'])
        new_mode = modes[(current_idx + 1) % len(modes)]
        
        STATE['mode'] = new_mode
        self.current_input = ''
        self.cursor_pos = 0
        self.expression_label.text = ''
        self.stat_const_indicator.text = ''
        
        if new_mode == 'COMP':
            if STATE['complex_mode']:
                self.mode_indicator.text = 'C'
            else:
                self.mode_indicator.text = 'D' if STATE['angle_mode'] == 'DEG' else 'R'
            self.update_display()
        elif new_mode == 'STAT':
            self.mode_indicator.text = 'D'
            self.stat_const_indicator.text = 'STAT'
            STATE['stat_data'] = []
            self.result_label.text = '0'
            self.expression_label.text = "Data: 0 items"
        elif new_mode == 'CONST':
            self.mode_indicator.text = 'D'
            self.stat_const_indicator.text = 'CONST'
            self.show_constant()

    def toggle_angle_mode(self):
        if STATE['angle_mode'] == 'DEG':
            STATE['angle_mode'] = 'RAD'
            if STATE['mode'] == 'COMP' and not STATE['complex_mode']:
                self.mode_indicator.text = 'R'
        else:
            STATE['angle_mode'] = 'DEG'
            if STATE['mode'] == 'COMP' and not STATE['complex_mode']:
                self.mode_indicator.text = 'D'

    def toggle_complex_mode(self):
        STATE['complex_mode'] = not STATE['complex_mode']
        if STATE['mode'] == 'COMP':
            if STATE['complex_mode']:
                self.mode_indicator.text = 'C'
            else:
                self.mode_indicator.text = 'D' if STATE['angle_mode'] == 'DEG' else 'R'

    def add_stat_data(self):
        try:
            val = float(self.current_input)
            STATE['stat_data'].append(val)
            self.expression_label.text = f"Data: {len(STATE['stat_data'])} items"
            self.current_input = ''
            self.cursor_pos = 0
            self.result_label.text = str(val)
        except:
            pass

    def calculate_stat(self):
        if len(STATE['stat_data']) < 2:
            self.expression_label.text = "Error: Need more data"
            self.result_label.text = "-"
            return
        try:
            mean = statistics.mean(STATE['stat_data'])
            stdev = statistics.stdev(STATE['stat_data'])
            self.expression_label.text = f"n={len(STATE['stat_data'])} s={round(stdev,4)}"
            self.result_label.text = f"{round(mean, 4)}"
        except:
            pass

    def show_constant(self):
        const_name, const_val = STATE['constants_list'][STATE['const_index']]
        self.expression_label.text = f"{const_name}"
        self.result_label.text = f"{const_val}"

    def select_constant(self):
        const_name, const_val = STATE['constants_list'][STATE['const_index']]
        STATE['mode'] = 'COMP'
        self.stat_const_indicator.text = ''
        if STATE['complex_mode']:
            self.mode_indicator.text = 'C'
        else:
            self.mode_indicator.text = 'D' if STATE['angle_mode'] == 'DEG' else 'R'
        self.current_input += str(const_val)
        self.cursor_pos = len(self.current_input)
        self.update_display()

    def toggle_shift(self, instance):
        STATE['shift_active'] = not STATE['shift_active']
        STATE['alpha_active'] = False 
        self.update_shift_ui()

    def toggle_alpha(self, instance):
        STATE['alpha_active'] = not STATE['alpha_active']
        STATE['shift_active'] = False 
        self.update_shift_ui()

    def update_shift_ui(self):
        if STATE['shift_active']:
            self.btn_shift.set_bg('#D99B2B') 
        else:
            self.btn_shift.set_bg('#8A7A9A')
            
        if STATE['alpha_active']:
            self.btn_alpha.set_bg('#C75C5C') 
        else:
            self.btn_alpha.set_bg('#8A7A9A')

        for btn in self.sci_buttons_list:
            if STATE['shift_active']:
                btn.set_text(btn.shift_text)
            else:
                for item in self.sci_buttons_data:
                    if item[2] == btn.val:
                        btn.set_text(item[0])
                        break

    def on_button_press(self, instance):
        val = instance.val
        self.cursor_visible = True
        
        if val == 'deg':
            self.toggle_angle_mode()
            return

        if STATE['mode'] == 'STAT':
            if val == 'M+': 
                self.add_stat_data()
            elif val == '=':
                self.calculate_stat()
            elif val == 'AC':
                STATE['stat_data'] = []
                self.expression_label.text = "Data: 0 items"
                self.result_label.text = '0'
            elif val == 'DEL':
                if STATE['stat_data']:
                    STATE['stat_data'].pop()
                    self.expression_label.text = f"Data: {len(STATE['stat_data'])} items"
            else:
                self.current_input += val
                self.cursor_pos = len(self.current_input)
                self.result_label.text = self.current_input
            return

        if STATE['mode'] == 'CONST':
            if val == '=':
                self.select_constant()
            return

        if STATE['shift_active']:
            if instance.lbl.text == 'sin-1': val = 'asin('
            elif instance.lbl.text == 'cos-1': val = 'acos('
            elif instance.lbl.text == 'tan-1': val = 'atan('
            elif instance.lbl.text == '10^x': val = '10**'
            elif instance.lbl.text == 'e^x': val = 'math.exp('
            elif instance.lbl.text == 'x!':
                try:
                    num = int(float(self.current_input))
                    self.current_input = str(math.factorial(num))
                    self.cursor_pos = len(self.current_input)
                    self.update_display()
                except:
                    self.result_label.text = 'Math ERROR'
                STATE['shift_active'] = False
                self.update_shift_ui()
                return
            elif instance.lbl.text == 'SOLVE':
                self.solve_equation()
                STATE['shift_active'] = False
                self.update_shift_ui()
                return
            elif instance.lbl.text == 'CMPLX': 
                self.toggle_complex_mode()
                STATE['shift_active'] = False
                self.update_shift_ui()
                return
            
            STATE['shift_active'] = False
            self.update_shift_ui()
        
        if val == 'int(':
            self.integrate_function()
            return

        if val == 'AC':
            self.current_input = ''
            self.cursor_pos = 0
            self.expression_label.text = ''
            self.update_display()
        elif val == 'DEL':
            if self.cursor_pos > 0:
                self.current_input = self.current_input[:self.cursor_pos-1] + self.current_input[self.cursor_pos:]
                self.cursor_pos -= 1
            self.update_display()
        elif val == '=':
            self.calculate()
        elif val == 'Ans':
            self.current_input = self.current_input[:self.cursor_pos] + str(self.last_ans) + self.current_input[self.cursor_pos:]
            self.cursor_pos += len(str(self.last_ans))
            self.update_display()
        elif val == 'S2D':
            self.toggle_sd()
        elif val == 'OFF':
            self.close_app(None)
        elif val == 'M+':
            try:
                STATE['memory'] += float(self.result_label.text)
            except: pass
        elif val == 'RCL':
            self.current_input = self.current_input[:self.cursor_pos] + str(STATE['memory']) + self.current_input[self.cursor_pos:]
            self.cursor_pos += len(str(STATE['memory']))
            self.update_display()
        else:
            self.current_input = self.current_input[:self.cursor_pos] + val + self.current_input[self.cursor_pos:]
            self.cursor_pos += len(val)
            self.update_display()

    def solve_equation(self):
        try:
            eq_str = self.current_input.replace('^', '**')
            def f(x):
                return eval(eq_str, {"x": x, "math": math})
            
            x0 = 1.0
            for _ in range(100):
                fx = f(x0)
                dfx = (f(x0 + 1e-5) - f(x0 - 1e-5)) / (2e-5)
                if abs(dfx) < 1e-10: break
                x1 = x0 - fx / dfx
                if abs(x1 - x0) < 1e-7:
                    self.expression_label.text = f"Solve: {self.current_input}"
                    self.result_label.text = f"x={round(x1, 6)}"
                    return
                x0 = x1
            self.expression_label.text = f"Solve: {self.current_input}"
            self.result_label.text = f"x={round(x0, 6)}"
        except:
            self.result_label.text = "Syntax ERROR"

    def integrate_function(self):
        try:
            f_str = self.current_input.replace('^', '**')
            a = 0
            b = 1
            
            n = 1000
            h = (b - a) / n
            integral = 0
            for i in range(n + 1):
                x = a + i * h
                y = eval(f_str, {"x": x, "math": math})
                if i == 0 or i == n:
                    integral += y
                elif i % 2 == 1:
                    integral += 4 * y
                else:
                    integral += 2 * y
            integral = (h / 3) * integral
            
            self.expression_label.text = f"Int({self.current_input})"
            self.result_label.text = f"{round(integral, 6)}"
        except Exception as e:
            self.result_label.text = "Syntax ERROR"

    def toggle_sd(self):
        try:
            val = float(self.current_input)
            from fractions import Fraction
            frac = Fraction(val).limit_denominator(1000)
            if frac.denominator != 1:
                self.result_label.text = f"{frac.numerator}/{frac.denominator}"
            else:
                self.result_label.text = str(frac.numerator)
        except:
            pass

    def update_display(self):
        if STATE['mode'] != 'COMP':
            return
            
        display_text = self.current_input.replace('math.', '').replace('**', '^')
        display_text = display_text.replace('sqrt(', 'sqrt(').replace('log10(', 'log(').replace('log(', 'ln(')
        
        if self.cursor_visible and self.cursor_pos >= 0 and self.cursor_pos <= len(display_text):
            display_text = display_text[:self.cursor_pos] + '|' + display_text[self.cursor_pos:]
        
        if not self.expression_label.text:
            self.result_label.text = display_text if display_text else ('0|' if self.cursor_visible else '0')
        else:
            self.expression_label.text = display_text

    def calculate(self):
        try:
            expr = self.current_input
            
            if STATE['angle_mode'] == 'DEG':
                expr = expr.replace('sin(', 'math.sin(math.radians(')
                expr = expr.replace('cos(', 'math.cos(math.radians(')
                expr = expr.replace('tan(', 'math.tan(math.radians(')
            else:
                expr = expr.replace('sin(', 'math.sin(')
                expr = expr.replace('cos(', 'math.cos(')
                expr = expr.replace('tan(', 'math.tan(')
                
            expr = expr.replace('asin(', 'math.asin(').replace('acos(', 'math.acos(').replace('atan(', 'math.atan(')

            expr = expr.replace('pi', str(math.pi)).replace('e', str(math.e))
            expr = expr.replace('sqrt', 'math.sqrt')
            expr = expr.replace('log10', 'math.log10').replace('log(', 'math.log(')
            expr = expr.replace('E', '*10**')
            
            if STATE['complex_mode']:
                expr = expr.replace('sqrt', 'cmath.sqrt')
                expr = expr.replace('i', '1j')
                
            if 'cmath' in expr:
                result = eval(expr, {"math": math, "cmath": cmath, "__builtins__": None}, {})
            else:
                result = eval(expr, {"math": math, "__builtins__": None}, {})
            
            if isinstance(result, (float, int)):
                if isinstance(result, float) and result.is_integer(): result = int(result)
                elif isinstance(result, float): result = round(result, 10)
            elif isinstance(result, complex):
                real = round(result.real, 6)
                imag = round(result.imag, 6)
                if real == 0:
                    result = f"{imag}i"
                elif imag == 0:
                    result = str(real)
                else:
                    result = f"{real}{'+' if imag>0 else ''}{imag}i"
            
            STATE['history'].append(self.current_input)
            STATE['history_index'] = -1
            
            self.expression_label.text = self.current_input + ' ='
            self.result_label.text = str(result)
            self.last_ans = result
            self.current_input = str(result)
            self.cursor_pos = len(self.current_input)
        except ZeroDivisionError:
            self.result_label.text = 'Math ERROR'
            self.expression_label.text = ''
            self.current_input = ''
            self.cursor_pos = 0
        except Exception as e:
            self.result_label.text = 'Syntax ERROR'
            self.expression_label.text = ''
            self.current_input = ''
            self.cursor_pos = 0

class CasioApp(App):
    def build(self):
        self.title = 'Casio fx-570ES PLUS'
        return CasioBody()

if __name__ == '__main__':
    CasioApp().run()