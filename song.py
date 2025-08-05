import wx
import pygame
import os
import random

# Inicializar o mixer de som
pygame.mixer.init()

class MusicPlayer(wx.Frame):
    def __init__(self):
        super().__init__(None, title='Rádio Belvedere', size=(400, 295))

        self.SetIcon(wx.Icon('music.ico', wx.BITMAP_TYPE_ICO))
        self.playlist = []
        self.intermission_audio = "Sonorização.mp3"  
        self.is_playing = False
        self.is_paused = False
        self.current_song_index = -1

        self.InitUI()

    def InitUI(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # Playlist
        self.playlist_box = wx.ListBox(panel, size=(100, 150), style=wx.LB_SINGLE)
        vbox.Add(self.playlist_box, flag=wx.ALL | wx.EXPAND, border=10)

        # Botões
        button_hbox = wx.BoxSizer(wx.HORIZONTAL)

        add_button = wx.Button(panel, label="⬆", size=(50, 30))
        add_button.SetToolTip("Adicionar Música/Pasta")
        add_button.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        add_button.Bind(wx.EVT_BUTTON, self.on_add_music_or_folder)
        button_hbox.Add(add_button, flag=wx.RIGHT, border=5)

        play_pause_button = wx.Button(panel, label="⏯️", size=(50, 30))
        play_pause_button.SetToolTip("Play/Pause")
        play_pause_button.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        play_pause_button.Bind(wx.EVT_BUTTON, self.on_play_pause)
        button_hbox.Add(play_pause_button, flag=wx.RIGHT, border=5)

        previous_button = wx.Button(panel, label="⏮️", size=(50, 30))
        previous_button.SetToolTip("Anterior")
        previous_button.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        previous_button.Bind(wx.EVT_BUTTON, self.on_previous)
        button_hbox.Add(previous_button, flag=wx.RIGHT, border=5)

        next_button = wx.Button(panel, label="⏭️", size=(50, 30))
        next_button.SetToolTip("Próximo")
        next_button.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        next_button.Bind(wx.EVT_BUTTON, self.on_next)
        button_hbox.Add(next_button, flag=wx.RIGHT, border=5)

        shuffle_button = wx.Button(panel, label="🔀", size=(50, 30))
        shuffle_button.SetToolTip("Aleatório")
        shuffle_button.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        shuffle_button.Bind(wx.EVT_BUTTON, self.on_toggle_shuffle)
        button_hbox.Add(shuffle_button, flag=wx.RIGHT, border=5)

        intermission_button = wx.Button(panel, label="🄱", size=(50, 30))
        intermission_button.SetToolTip("Adicionar o Interlúdio")
        intermission_button.SetFont(wx.Font(14, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
        intermission_button.Bind(wx.EVT_BUTTON, self.on_select_intermission)
        button_hbox.Add(intermission_button, flag=wx.RIGHT, border=5)

        vbox.Add(button_hbox, flag=wx.ALIGN_CENTER | wx.ALL, border=10)

        # Status label
        self.status_label = wx.StaticText(panel, label="Status: Parado")
        vbox.Add(self.status_label, flag=wx.ALL | wx.CENTER, border=10)

        panel.SetSizer(vbox)
        panel.Layout()  # Garante que o layout é ajustado

        self.Centre()

    def on_add_music_or_folder(self, event):
        with wx.FileDialog(self, "Escolha músicas", wildcard="MP3 files (*.mp3)|*.mp3", style=wx.FD_OPEN | wx.FD_MULTIPLE) as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                paths = dlg.GetPaths()
                for path in paths:
                    if path not in self.playlist:
                        self.playlist.append(path)
                        self.playlist_box.Append(os.path.basename(path))

        with wx.DirDialog(self, "Escolha uma pasta") as dir_dlg:
            if dir_dlg.ShowModal() == wx.ID_OK:
                folder = dir_dlg.GetPath()
                for filename in os.listdir(folder):
                    if filename.endswith(".mp3"):
                        full_path = os.path.join(folder, filename)
                        if full_path not in self.playlist:
                            self.playlist.append(full_path)
                            self.playlist_box.Append(filename)

    def on_play_pause(self, event):
        if not self.playlist:
            wx.MessageBox('Playlist está vazia!', 'Erro', wx.OK | wx.ICON_ERROR)
            return

        if self.is_playing:
            if self.is_paused:
                pygame.mixer.music.unpause()
                self.status_label.SetLabel("Status: Tocando")
                self.is_paused = False
            else:
                pygame.mixer.music.pause()
                self.status_label.SetLabel("Status: Pausado")
                self.is_paused = True
        else:
            self.current_song_index = (self.current_song_index + 1) % len(self.playlist)
            self.play_song()

    def play_song(self):
        if self.current_song_index < 0:
            self.current_song_index = 0

        song = self.playlist[self.current_song_index]
        self.status_label.SetLabel(f"Tocando: {os.path.basename(song)}")
        pygame.mixer.music.load(song)
        pygame.mixer.music.play()
        self.is_playing = True

    def on_next(self, event):
        if self.playlist:
            self.current_song_index = (self.current_song_index + 1) % len(self.playlist)
            self.play_song()

    def on_previous(self, event):
        if self.playlist:
            self.current_song_index = (self.current_song_index - 1) % len(self.playlist)
            self.play_song()

    def on_toggle_shuffle(self, event):
        # Implementar a funcionalidade de shuffle aqui se desejado
        pass

    def on_select_intermission(self, event):
        with wx.FileDialog(self, "Escolha o áudio de interlúdio", wildcard="MP3 files (*.mp3)|*.mp3") as dlg:
            if dlg.ShowModal() == wx.ID_OK:
                self.intermission_audio = dlg.GetPath()
                self.status_label.SetLabel(f"Interlúdio: {os.path.basename(self.intermission_audio)} selecionado")

if __name__ == "__main__":
    app = wx.App(False)
    player = MusicPlayer()
    player.Show()
    app.MainLoop()
