"""
Juego del Ahorcado Accesible
Totalmente accesible con lectores de pantalla
"""
import wx
import pygame
from game_logic import HangmanGame

# Intentar importar accessible_output2 para hablar con lectores de pantalla
try:
    from accessible_output2.outputs.auto import Auto
    speaker = Auto()
    SPEECH_AVAILABLE = True
except:
    SPEECH_AVAILABLE = False
    speaker = None


class HangmanFrame(wx.Frame):
    def __init__(self):
        super().__init__(parent=None, title='Ahorcado Accesible')
        self.game = HangmanGame()
        
        # Inicializar pygame para sonidos
        pygame.mixer.init()
        self.load_sounds()
        
        # Estado
        self.in_game = False
        
        self.init_ui()
        self.create_menu_bar()
        self.create_status_bar()
        self.show_start_screen()
        
        self.Centre()
        self.Show()
        
    def load_sounds(self):
        """Carga los sonidos del juego"""
        try:
            # Crear sonidos sintéticos si no existen archivos
            import numpy as np
            
            # Sonido correcto (acorde mayor ascendente)
            self.sound_correct = self.generate_melody([523, 659], 0.12)  # Do5-Mi5
            
            # Sonido incorrecto (acorde menor descendente)
            self.sound_wrong = self.generate_melody([392, 311], 0.15)  # Sol4-Mib4
            
            # Sonido ganar (melodía triunfal)
            self.sound_win = self.generate_melody([523, 659, 784, 1047], 0.18)  # Do5-Mi5-Sol5-Do6
            
            # Sonido perder (melodía triste)
            self.sound_lose = self.generate_melody([523, 466, 392, 311], 0.18)  # Do5-Sib4-Sol4-Mib4
        except:
            # Si falla, desactivar sonidos
            self.sound_correct = None
            self.sound_wrong = None
            self.sound_win = None
            self.sound_lose = None
    
    def generate_tone(self, frequency, duration):
        """Genera un tono con armónicos para sonido más rico"""
        try:
            import numpy as np
            sample_rate = 22050
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples)
            
            # Onda fundamental + armónicos para sonido más rico
            wave = np.sin(2 * np.pi * frequency * t)  # Fundamental
            wave += 0.3 * np.sin(2 * np.pi * frequency * 2 * t)  # 2º armónico
            wave += 0.15 * np.sin(2 * np.pi * frequency * 3 * t)  # 3º armónico
            wave /= 1.45  # Normalizar
            
            # Aplicar fade in/out para evitar clicks
            fade_samples = int(sample_rate * 0.02)
            wave[:fade_samples] *= np.linspace(0, 1, fade_samples)
            wave[-fade_samples:] *= np.linspace(1, 0, fade_samples)
            
            # Convertir a 16-bit
            wave = (wave * 32767 * 0.7).astype(np.int16)
            
            # Crear sonido stereo
            stereo_wave = np.column_stack((wave, wave))
            
            sound = pygame.sndarray.make_sound(stereo_wave)
            return sound
        except:
            return None
    
    def generate_melody(self, frequencies, note_duration):
        """Genera una melodía con varias notas y armónicos"""
        try:
            import numpy as np
            sample_rate = 22050
            samples_per_note = int(sample_rate * note_duration)
            total_samples = samples_per_note * len(frequencies)
            
            wave = np.zeros(total_samples)
            
            for i, freq in enumerate(frequencies):
                start = i * samples_per_note
                end = start + samples_per_note
                t = np.linspace(0, note_duration, samples_per_note)
                
                # Nota con armónicos
                note = np.sin(2 * np.pi * freq * t)
                note += 0.3 * np.sin(2 * np.pi * freq * 2 * t)
                note += 0.15 * np.sin(2 * np.pi * freq * 3 * t)
                note /= 1.45
                
                # Fade in/out para cada nota
                fade_samples = int(sample_rate * 0.02)
                note[:fade_samples] *= np.linspace(0, 1, fade_samples)
                note[-fade_samples:] *= np.linspace(1, 0, fade_samples)
                
                wave[start:end] = note
            
            # Convertir a 16-bit
            wave = (wave * 32767 * 0.7).astype(np.int16)
            
            # Crear sonido stereo
            stereo_wave = np.column_stack((wave, wave))
            
            sound = pygame.sndarray.make_sound(stereo_wave)
            return sound
        except:
            return None
    
    def play_sound(self, sound):
        """Reproduce un sonido si está disponible"""
        if sound:
            try:
                sound.play()
            except:
                pass
    
    def speak_to_nvda(self, message):
        """Envía un mensaje directamente al lector de pantalla"""
        if SPEECH_AVAILABLE and speaker:
            try:
                speaker.speak(message, interrupt=True)
            except:
                # Si falla, usar la barra de estado
                if hasattr(self, 'statusbar'):
                    self.statusbar.SetStatusText(message)
        else:
            # Sin accessible_output2, usar la barra de estado
            if hasattr(self, 'statusbar'):
                self.statusbar.SetStatusText(message)
    

        
    def init_ui(self):
        """Inicializa la interfaz"""
        self.panel = wx.Panel(self)
        self.main_sizer = wx.BoxSizer(wx.VERTICAL)
        self.panel.SetSizer(self.main_sizer)
        
    def show_start_screen(self):
        """Muestra la pantalla de inicio"""
        self.clear_panel()
        self.in_game = False
        
        # Título
        title = wx.StaticText(self.panel, label='Bienvenido al Ahorcado Accesible')
        font = title.GetFont()
        font.PointSize += 4
        font = font.Bold()
        title.SetFont(font)
        self.main_sizer.Add(title, 0, wx.ALL | wx.CENTER, 20)
        
        # Información actual
        info_text = f"Categoría actual: {self.game.category}\n"
        info_text += f"Dificultad: {self.game.difficulty}\n\n"
        info_text += "Presiona:\n"
        info_text += "- Enter o botón Jugar para empezar\n"
        info_text += "- C para cambiar categoría\n"
        info_text += "- D para cambiar dificultad"
        
        info = wx.StaticText(self.panel, label=info_text)
        self.main_sizer.Add(info, 0, wx.ALL | wx.CENTER, 10)
        
        # Botones
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        self.btn_play = wx.Button(self.panel, label='&Jugar (Enter)')
        self.btn_play.Bind(wx.EVT_BUTTON, self.on_start_game)
        btn_sizer.Add(self.btn_play, 0, wx.ALL, 5)
        
        self.btn_category = wx.Button(self.panel, label='&Categoría (C)')
        self.btn_category.Bind(wx.EVT_BUTTON, self.on_change_category)
        btn_sizer.Add(self.btn_category, 0, wx.ALL, 5)
        
        self.btn_difficulty = wx.Button(self.panel, label='&Dificultad (D)')
        self.btn_difficulty.Bind(wx.EVT_BUTTON, self.on_change_difficulty)
        btn_sizer.Add(self.btn_difficulty, 0, wx.ALL, 5)
        
        self.main_sizer.Add(btn_sizer, 0, wx.ALL | wx.CENTER, 10)
        
        # Bind teclas
        self.panel.Bind(wx.EVT_CHAR_HOOK, self.on_start_key_press)
        
        self.panel.Layout()
        self.btn_play.SetFocus()
        
    def show_game_screen(self):
        """Muestra la pantalla de juego"""
        self.clear_panel()
        self.in_game = True
        
        # Información del juego
        info_box = wx.StaticBox(self.panel, label='Estado del juego')
        info_sizer = wx.StaticBoxSizer(info_box, wx.VERTICAL)
        
        self.game_info = wx.TextCtrl(self.panel, style=wx.TE_READONLY | wx.TE_MULTILINE, size=(-1, 120))
        self.update_game_info()
        info_sizer.Add(self.game_info, 1, wx.EXPAND | wx.ALL, 5)
        
        self.main_sizer.Add(info_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        # Palabra
        word_box = wx.StaticBox(self.panel, label='Palabra')
        word_sizer = wx.StaticBoxSizer(word_box, wx.VERTICAL)
        
        self.word_display = wx.StaticText(self.panel, label=self.game.get_display_word())
        font = self.word_display.GetFont()
        font.PointSize += 8
        font = font.Bold()
        self.word_display.SetFont(font)
        word_sizer.Add(self.word_display, 0, wx.ALL | wx.CENTER, 10)
        
        # Label de retroalimentación para NVDA (usando TextCtrl para que sea leído)
        self.feedback_label = wx.TextCtrl(self.panel, value='Escribe una letra para empezar', 
                                          style=wx.TE_READONLY | wx.TE_CENTRE, size=(400, 30))
        word_sizer.Add(self.feedback_label, 0, wx.ALL | wx.CENTER, 5)
        
        self.main_sizer.Add(word_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        # Controles
        controls_box = wx.StaticBox(self.panel, label='Controles')
        controls_sizer = wx.StaticBoxSizer(controls_box, wx.VERTICAL)
        
        # Campo de entrada
        input_sizer = wx.BoxSizer(wx.HORIZONTAL)
        input_label = wx.StaticText(self.panel, label='Ingresa una letra:')
        input_sizer.Add(input_label, 0, wx.ALL | wx.CENTER, 5)
        
        self.letter_input = wx.TextCtrl(self.panel, size=(50, -1))
        self.letter_input.SetMaxLength(1)
        self.letter_input.Bind(wx.EVT_CHAR, self.on_letter_char)
        input_sizer.Add(self.letter_input, 0, wx.ALL, 5)
        
        controls_sizer.Add(input_sizer, 0, wx.ALL, 5)
        
        # Botones
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        self.btn_guess_letter = wx.Button(self.panel, label='Adivinar &letra (Enter)')
        self.btn_guess_letter.Bind(wx.EVT_BUTTON, self.on_guess_letter)
        btn_sizer.Add(self.btn_guess_letter, 0, wx.ALL, 5)
        
        self.btn_guess_word = wx.Button(self.panel, label='Adivinar &palabra')
        self.btn_guess_word.Bind(wx.EVT_BUTTON, self.on_guess_word)
        btn_sizer.Add(self.btn_guess_word, 0, wx.ALL, 5)
        
        self.btn_hint = wx.Button(self.panel, label='&Pista (Ctrl+P)')
        self.btn_hint.Bind(wx.EVT_BUTTON, self.on_hint)
        btn_sizer.Add(self.btn_hint, 0, wx.ALL, 5)
        
        self.btn_abandon = wx.Button(self.panel, label='&Abandonar')
        self.btn_abandon.Bind(wx.EVT_BUTTON, self.on_abandon)
        btn_sizer.Add(self.btn_abandon, 0, wx.ALL, 5)
        
        controls_sizer.Add(btn_sizer, 0, wx.ALL | wx.CENTER, 5)
        
        self.main_sizer.Add(controls_sizer, 0, wx.EXPAND | wx.ALL, 10)
        
        self.panel.Layout()
        self.letter_input.SetFocus()
        
    def clear_panel(self):
        """Limpia el panel"""
        self.main_sizer.Clear(True)
        
    def update_game_info(self):
        """Actualiza la información del juego"""
        if hasattr(self, 'game_info'):
            self.game_info.SetValue(self.game.get_game_state())
            
    def update_word_display(self):
        """Actualiza la visualización de la palabra"""
        if hasattr(self, 'word_display'):
            self.word_display.SetLabel(self.game.get_display_word())
            
    def on_start_key_press(self, event):
        """Maneja teclas en pantalla de inicio"""
        keycode = event.GetKeyCode()
        
        # Solo procesar atajos si el foco está en un botón (no en un campo de texto)
        focused = wx.Window.FindFocus()
        if isinstance(focused, wx.TextCtrl):
            event.Skip()
            return
        
        if keycode == wx.WXK_RETURN:
            self.on_start_game(event)
        elif keycode == ord('C') or keycode == ord('c'):
            self.on_change_category(event)
        elif keycode == ord('D') or keycode == ord('d'):
            self.on_change_difficulty(event)
        else:
            event.Skip()
            
    def on_letter_char(self, event):
        """Maneja entrada de letra"""
        keycode = event.GetKeyCode()
        
        if keycode == wx.WXK_RETURN:
            self.on_guess_letter(event)
        elif keycode >= 32 and keycode <= 126:
            # Solo permitir letras
            char = chr(keycode)
            if char.isalpha():
                event.Skip()
        else:
            event.Skip()
            
    def on_start_game(self, event):
        """Inicia una nueva partida"""
        success, msg = self.game.start_new_game()
        if success:
            self.show_game_screen()
            self.statusbar.SetStatusText(msg)
        else:
            wx.MessageBox(msg, 'Error', wx.OK | wx.ICON_ERROR)
            
    def on_guess_letter(self, event):
        """Adivina una letra"""
        letter = self.letter_input.GetValue()
        
        if not letter:
            wx.MessageBox('Debes ingresar una letra', 'Error', wx.OK | wx.ICON_ERROR)
            return
        
        success, msg = self.game.guess_letter(letter)
        
        # Reproducir sonido
        if self.game.game_over:
            if self.game.won:
                self.play_sound(self.sound_win)
            else:
                self.play_sound(self.sound_lose)
        elif success:
            self.play_sound(self.sound_correct)
        else:
            self.play_sound(self.sound_wrong)
        
        # Actualizar interfaz
        self.update_game_info()
        self.update_word_display()
        self.letter_input.Clear()
        self.statusbar.SetStatusText(msg)
        
        # Retroalimentación para NVDA
        if not self.game.game_over:
            feedback = msg + ". Palabra: " + self.game.get_display_word_for_speech()
            # Actualizar el campo de feedback
            self.feedback_label.SetValue(feedback)
            # Hablar directamente sin mover el foco
            self.speak_to_nvda(feedback)
            self.letter_input.SetFocus()
        
        # Verificar fin de juego
        if self.game.game_over:
            self.on_game_over()
        else:
            self.letter_input.SetFocus()
            
    def on_guess_word(self, event):
        """Adivina la palabra completa"""
        dlg = wx.TextEntryDialog(self, 'Escribe la palabra completa:', 'Adivinar palabra')
        
        if dlg.ShowModal() == wx.ID_OK:
            word = dlg.GetValue()
            if word:
                success, msg = self.game.guess_word(word)
                
                # Reproducir sonido
                if self.game.game_over:
                    if self.game.won:
                        self.play_sound(self.sound_win)
                    else:
                        self.play_sound(self.sound_lose)
                elif success:
                    self.play_sound(self.sound_correct)
                else:
                    self.play_sound(self.sound_wrong)
                
                self.update_game_info()
                self.update_word_display()
                self.statusbar.SetStatusText(msg)
                
                if self.game.game_over:
                    self.on_game_over()
                    
        dlg.Destroy()
        self.letter_input.SetFocus()
        
    def on_hint(self, event):
        """Pide una pista"""
        result = wx.MessageBox(
            'Una pista te costará 1 intento. ¿Continuar?',
            'Pista',
            wx.YES_NO | wx.ICON_QUESTION
        )
        
        if result == wx.YES:
            success, msg = self.game.get_hint()
            
            self.update_game_info()
            self.update_word_display()
            self.statusbar.SetStatusText(msg)
            
            if self.game.game_over:
                self.on_game_over()
                
        if hasattr(self, 'letter_input'):
            self.letter_input.SetFocus()
            
    def on_abandon(self, event):
        """Abandona la partida actual"""
        result = wx.MessageBox(
            '¿Seguro que quieres abandonar la partida?',
            'Abandonar',
            wx.YES_NO | wx.ICON_QUESTION
        )
        
        if result == wx.YES:
            self.show_start_screen()
            self.statusbar.SetStatusText('Partida abandonada')
            
    def on_game_over(self):
        """Maneja el fin del juego"""
        if self.game.won:
            title = '¡Felicidades!'
            main_msg = f'Has ganado. La palabra era: {self.game.word}'
        else:
            title = 'Has perdido'
            main_msg = f'La palabra era: {self.game.word}'
        
        # Hablar el resultado primero
        self.speak_to_nvda(main_msg)
        
        # Crear diálogo personalizado más accesible
        dlg = wx.Dialog(self, title=title, size=(400, 200))
        panel = wx.Panel(dlg)
        sizer = wx.BoxSizer(wx.VERTICAL)
        
        # Mensaje principal
        msg_text = wx.StaticText(panel, label=main_msg)
        font = msg_text.GetFont()
        font.PointSize += 2
        msg_text.SetFont(font)
        sizer.Add(msg_text, 0, wx.ALL | wx.CENTER, 15)
        
        # Pregunta
        question = wx.StaticText(panel, label='¿Qué quieres hacer?')
        sizer.Add(question, 0, wx.ALL | wx.CENTER, 10)
        
        # Botones
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        
        btn_play_again = wx.Button(panel, wx.ID_YES, 'Jugar otra vez')
        btn_play_again.SetDefault()
        btn_play_again.Bind(wx.EVT_BUTTON, lambda e: dlg.EndModal(wx.ID_YES))
        btn_sizer.Add(btn_play_again, 0, wx.ALL, 5)
        
        btn_go_home = wx.Button(panel, wx.ID_NO, 'Volver al inicio')
        btn_go_home.Bind(wx.EVT_BUTTON, lambda e: dlg.EndModal(wx.ID_NO))
        btn_sizer.Add(btn_go_home, 0, wx.ALL, 5)
        
        sizer.Add(btn_sizer, 0, wx.ALL | wx.CENTER, 10)
        
        panel.SetSizer(sizer)
        dlg.Centre()
        
        result = dlg.ShowModal()
        dlg.Destroy()
        
        if result == wx.ID_YES:
            self.on_start_game(None)
        else:
            self.show_start_screen()
            
    def on_change_category(self, event):
        """Cambia la categoría"""
        categories = self.game.get_categories()
        
        dlg = wx.SingleChoiceDialog(
            self,
            'Selecciona una categoría:',
            'Cambiar categoría',
            categories
        )
        
        # Seleccionar categoría actual
        try:
            current_index = categories.index(self.game.category)
            dlg.SetSelection(current_index)
        except:
            pass
        
        if dlg.ShowModal() == wx.ID_OK:
            self.game.category = dlg.GetStringSelection()
            self.statusbar.SetStatusText(f'Categoría cambiada a: {self.game.category}')
            
            if not self.in_game:
                self.show_start_screen()
                
        dlg.Destroy()
        
    def on_change_difficulty(self, event):
        """Cambia la dificultad"""
        difficulties = ['Fácil', 'Normal', 'Difícil']
        
        dlg = wx.SingleChoiceDialog(
            self,
            'Selecciona la dificultad:\n\nFácil: 8 intentos\nNormal: 6 intentos\nDifícil: 4 intentos',
            'Cambiar dificultad',
            difficulties
        )
        
        # Seleccionar dificultad actual
        try:
            current_index = difficulties.index(self.game.difficulty)
            dlg.SetSelection(current_index)
        except:
            pass
        
        if dlg.ShowModal() == wx.ID_OK:
            difficulty = dlg.GetStringSelection()
            self.game.set_difficulty(difficulty)
            self.statusbar.SetStatusText(f'Dificultad cambiada a: {difficulty}')
            
            if not self.in_game:
                self.show_start_screen()
                
        dlg.Destroy()
        
    def create_menu_bar(self):
        """Crea la barra de menú"""
        menubar = wx.MenuBar()
        
        # Menú Archivo
        file_menu = wx.Menu()
        file_menu.Append(wx.ID_NEW, '&Nueva partida\tCtrl+N')
        file_menu.Append(wx.ID_HOME, 'Volver al &inicio\tCtrl+I')
        file_menu.AppendSeparator()
        file_menu.Append(wx.ID_EXIT, '&Salir\tAlt+F4')
        menubar.Append(file_menu, '&Archivo')
        
        # Menú Juego
        game_menu = wx.Menu()
        game_menu.Append(wx.ID_ANY, '&Pista\tCtrl+P')
        game_menu.Append(wx.ID_ANY, '&Repetir estado\tCtrl+R')
        menubar.Append(game_menu, '&Juego')
        
        # Menú Palabras
        words_menu = wx.Menu()
        self.menu_add_words = words_menu.Append(wx.ID_ANY, '&Añadir palabras\tCtrl+A')
        self.menu_view_words = words_menu.Append(wx.ID_ANY, '&Ver palabras de categoría')
        self.menu_new_category = words_menu.Append(wx.ID_ANY, '&Crear nueva categoría')
        self.menu_delete_words = words_menu.Append(wx.ID_ANY, '&Eliminar palabras')
        self.menu_delete_category = words_menu.Append(wx.ID_ANY, 'Eliminar ca&tegoría')
        menubar.Append(words_menu, '&Palabras')
        
        # Menú Ayuda
        help_menu = wx.Menu()
        help_menu.Append(wx.ID_HELP, '&Instrucciones\tF1')
        help_menu.Append(wx.ID_ABOUT, '&Acerca de')
        menubar.Append(help_menu, 'A&yuda')
        
        self.SetMenuBar(menubar)
        
        # Bind eventos
        self.Bind(wx.EVT_MENU, self.on_new_game, id=wx.ID_NEW)
        self.Bind(wx.EVT_MENU, self.on_go_home, id=wx.ID_HOME)
        self.Bind(wx.EVT_MENU, self.on_exit, id=wx.ID_EXIT)
        self.Bind(wx.EVT_MENU, self.on_menu_hint, id=game_menu.FindItemByPosition(0).GetId())
        self.Bind(wx.EVT_MENU, self.on_repeat_state, id=game_menu.FindItemByPosition(1).GetId())
        self.Bind(wx.EVT_MENU, self.on_add_words, id=self.menu_add_words.GetId())
        self.Bind(wx.EVT_MENU, self.on_view_words, id=self.menu_view_words.GetId())
        self.Bind(wx.EVT_MENU, self.on_new_category, id=self.menu_new_category.GetId())
        self.Bind(wx.EVT_MENU, self.on_delete_words, id=self.menu_delete_words.GetId())
        self.Bind(wx.EVT_MENU, self.on_delete_category, id=self.menu_delete_category.GetId())
        self.Bind(wx.EVT_MENU, self.on_instructions, id=wx.ID_HELP)
        self.Bind(wx.EVT_MENU, self.on_about, id=wx.ID_ABOUT)
        
    def create_status_bar(self):
        """Crea la barra de estado"""
        self.statusbar = self.CreateStatusBar()
        self.statusbar.SetStatusText('Listo')
        
    def on_new_game(self, event):
        """Nueva partida desde menú"""
        if self.in_game:
            result = wx.MessageBox(
                'Hay una partida en curso. ¿Quieres abandonarla?',
                'Nueva partida',
                wx.YES_NO | wx.ICON_QUESTION
            )
            if result == wx.NO:
                return
        
        self.on_start_game(event)
        
    def on_go_home(self, event):
        """Vuelve al inicio"""
        if self.in_game:
            result = wx.MessageBox(
                'Hay una partida en curso. ¿Quieres abandonarla?',
                'Volver al inicio',
                wx.YES_NO | wx.ICON_QUESTION
            )
            if result == wx.NO:
                return
        
        self.show_start_screen()
        
    def on_exit(self, event):
        """Sale del juego"""
        self.Close()
        
    def on_menu_hint(self, event):
        """Pista desde menú"""
        if self.in_game:
            self.on_hint(event)
        else:
            wx.MessageBox('Debes estar en una partida para pedir pistas', 'Info', wx.OK | wx.ICON_INFORMATION)
            
    def on_repeat_state(self, event):
        """Repite el estado actual"""
        if self.in_game:
            state = self.game.get_game_state()
            state += f"\nPalabra: {self.game.get_display_word_for_speech()}"
            wx.MessageBox(state, 'Estado del juego', wx.OK | wx.ICON_INFORMATION)
        else:
            wx.MessageBox('No hay partida en curso', 'Info', wx.OK | wx.ICON_INFORMATION)
            
    def on_add_words(self, event):
        """Añade palabras personalizadas"""
        # Seleccionar categoría
        categories = self.game.get_categories()
        
        dlg = wx.SingleChoiceDialog(
            self,
            'Selecciona la categoría donde añadir palabras:',
            'Añadir palabras',
            categories
        )
        
        if dlg.ShowModal() == wx.ID_OK:
            category = dlg.GetStringSelection()
            dlg.Destroy()
            
            # Pedir palabras
            dlg2 = wx.TextEntryDialog(
                self,
                f'Escribe las palabras para {category}, separadas por comas:',
                'Añadir palabras'
            )
            
            if dlg2.ShowModal() == wx.ID_OK:
                words = dlg2.GetValue()
                if words:
                    success, msg = self.game.add_custom_words(category, words)
                    if success:
                        wx.MessageBox(msg, 'Éxito', wx.OK | wx.ICON_INFORMATION)
                    else:
                        wx.MessageBox(msg, 'Error', wx.OK | wx.ICON_ERROR)
                        
            dlg2.Destroy()
        else:
            dlg.Destroy()
            
    def on_view_words(self, event):
        """Ver palabras de una categoría"""
        categories = self.game.get_categories()
        
        dlg = wx.SingleChoiceDialog(
            self,
            'Selecciona la categoría:',
            'Ver palabras',
            categories
        )
        
        if dlg.ShowModal() == wx.ID_OK:
            category = dlg.GetStringSelection()
            words = self.game.get_all_words(category)
            
            words_text = f"Palabras en {category} ({len(words)} palabras):\n\n"
            words_text += ', '.join(sorted(words))
            
            wx.MessageBox(words_text, f'Palabras de {category}', wx.OK | wx.ICON_INFORMATION)
            
        dlg.Destroy()
        
    def on_new_category(self, event):
        """Crea una nueva categoría"""
        dlg = wx.TextEntryDialog(
            self,
            'Nombre de la nueva categoría:',
            'Crear categoría'
        )
        
        if dlg.ShowModal() == wx.ID_OK:
            category = dlg.GetValue().strip()
            if category:
                dlg.Destroy()
                
                # Pedir palabras
                dlg2 = wx.TextEntryDialog(
                    self,
                    f'Escribe las palabras para {category}, separadas por comas:',
                    'Añadir palabras'
                )
                
                if dlg2.ShowModal() == wx.ID_OK:
                    words = dlg2.GetValue()
                    if words:
                        success, msg = self.game.add_custom_words(category, words)
                        if success:
                            wx.MessageBox(f'Categoría {category} creada correctamente\n{msg}', 'Éxito', wx.OK | wx.ICON_INFORMATION)
                        else:
                            wx.MessageBox(msg, 'Error', wx.OK | wx.ICON_ERROR)
                            
                dlg2.Destroy()
            else:
                wx.MessageBox('Debes ingresar un nombre', 'Error', wx.OK | wx.ICON_ERROR)
                dlg.Destroy()
        else:
            dlg.Destroy()
            
    def on_delete_words(self, event):
        """Elimina palabras personalizadas"""
        # Verificar si hay palabras personalizadas
        if not self.game.custom_words:
            wx.MessageBox('No hay palabras personalizadas para eliminar', 'Info', wx.OK | wx.ICON_INFORMATION)
            return
        
        # Seleccionar categoría
        categories = sorted(list(self.game.custom_words.keys()))
        
        dlg = wx.SingleChoiceDialog(
            self,
            'Selecciona la categoría:',
            'Eliminar palabras',
            categories
        )
        
        if dlg.ShowModal() == wx.ID_OK:
            category = dlg.GetStringSelection()
            dlg.Destroy()
            
            # Mostrar palabras de la categoría
            words = sorted(self.game.custom_words[category])
            
            dlg2 = wx.MultiChoiceDialog(
                self,
                f'Selecciona las palabras a eliminar de {category}:',
                'Eliminar palabras',
                words
            )
            
            if dlg2.ShowModal() == wx.ID_OK:
                selections = dlg2.GetSelections()
                if selections:
                    words_to_delete = [words[i] for i in selections]
                    
                    # Confirmar
                    result = wx.MessageBox(
                        f'¿Eliminar {len(words_to_delete)} palabra(s) de {category}?',
                        'Confirmar',
                        wx.YES_NO | wx.ICON_QUESTION
                    )
                    
                    if result == wx.YES:
                        deleted = 0
                        for word in words_to_delete:
                            success, msg = self.game.remove_word(category, word)
                            if success:
                                deleted += 1
                        
                        wx.MessageBox(f'Se eliminaron {deleted} palabra(s) de {category}', 'Éxito', wx.OK | wx.ICON_INFORMATION)
                        
            dlg2.Destroy()
        else:
            dlg.Destroy()
        
    def on_delete_category(self, event):
        """Elimina una categoría personalizada"""
        # Verificar si hay categorías personalizadas
        if not self.game.custom_words:
            wx.MessageBox('No hay categorías personalizadas para eliminar', 'Info', wx.OK | wx.ICON_INFORMATION)
            return
        
        categories = sorted(list(self.game.custom_words.keys()))
        
        dlg = wx.SingleChoiceDialog(
            self,
            'Selecciona la categoría a eliminar:',
            'Eliminar categoría',
            categories
        )
        
        if dlg.ShowModal() == wx.ID_OK:
            category = dlg.GetStringSelection()
            word_count = len(self.game.custom_words[category])
            
            # Confirmar
            result = wx.MessageBox(
                f'¿Eliminar la categoría {category} con {word_count} palabra(s)?',
                'Confirmar',
                wx.YES_NO | wx.ICON_QUESTION
            )
            
            if result == wx.YES:
                success, msg = self.game.delete_category(category)
                if success:
                    wx.MessageBox(msg, 'Éxito', wx.OK | wx.ICON_INFORMATION)
                    
                    # Si era la categoría actual, cambiar a una predeterminada
                    if self.game.category == category:
                        self.game.category = "Animales"
                        if not self.in_game:
                            self.show_start_screen()
                else:
                    wx.MessageBox(msg, 'Error', wx.OK | wx.ICON_ERROR)
                    
        dlg.Destroy()
        
    def on_instructions(self, event):
        """Muestra las instrucciones"""
        instructions = """INSTRUCCIONES DEL JUEGO

Objetivo:
Adivina la palabra oculta letra por letra antes de quedarte sin intentos.

Cómo jugar:
1. Ingresa una letra en el campo de texto
2. Presiona Enter o el botón "Adivinar letra"
3. Si aciertas, la letra se revela en la palabra
4. Si fallas, pierdes un intento

Opciones:
- Adivinar palabra: Intenta adivinar la palabra completa
- Pista: Revela una letra (cuesta 1 intento)
- Abandonar: Termina la partida actual

Dificultades:
- Fácil: 8 intentos
- Normal: 6 intentos
- Difícil: 4 intentos

Atajos de teclado:
- Ctrl+N: Nueva partida
- Ctrl+I: Volver al inicio
- Ctrl+P: Pedir pista
- Ctrl+R: Repetir estado
- Ctrl+A: Añadir palabras
- F1: Ayuda
"""
        wx.MessageBox(instructions, 'Instrucciones', wx.OK | wx.ICON_INFORMATION)
        
    def on_about(self, event):
        """Muestra información sobre el juego"""
        info = wx.adv.AboutDialogInfo()
        info.SetName('Ahorcado Accesible')
        info.SetVersion('1.0')
        info.SetDescription('Juego accesible\n\nPor krawid - 2025')
        wx.adv.AboutBox(info)


if __name__ == '__main__':
    app = wx.App()
    frame = HangmanFrame()
    app.MainLoop()
