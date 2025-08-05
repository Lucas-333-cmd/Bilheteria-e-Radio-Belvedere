import wx
import pygame
import random
import time
import os
from threading import Thread

# Inicializar o mixer de som
pygame.mixer.init()

class VolumeControl(wx.Panel):
    def __init__(self, parent):
        super().__init__(parent)
        self.value = 50
        self.Bind(wx.EVT_PAINT, self.OnPaint)
        self.Bind(wx.EVT_LEFT_DOWN, self.OnLeftDown)
        self.Bind(wx.EVT_MOTION, self.OnMotion)
        self.SetSize((30, 200))  # Define um tamanho fixo para o painel

    def OnPaint(self, event):
        dc = wx.PaintDC(self)
        width, height = self.GetSize()
        
        # Desenha o fundo
        dc.SetBrush(wx.Brush(wx.Colour(200, 200, 200)))
        dc.DrawRectangle(0, 0, width, height)
        
        # Desenha a barra de volume
        bar_width = width - 20
        bar_height = height - 20
        dc.SetBrush(wx.Brush(wx.Colour(100, 100, 255)))
        dc.DrawRectangle(10, 10, bar_width, bar_height)
        
        # Desenha o nível de volume
        level_height = int((self.value / 100) * bar_height)  # Convertido para int
        dc.SetBrush(wx.Brush(wx.Colour(255, 100, 100)))
        dc.DrawRectangle(10, 10 + bar_height - level_height, bar_width, level_height)

    def OnLeftDown(self, event):
        self.UpdateVolume(event.GetPosition())
    
    def OnMotion(self, event):
        if event.Dragging() and event.LeftIsDown():
            self.UpdateVolume(event.GetPosition())

    def UpdateVolume(self, position):
        width, height = self.GetSize()
        volume = 100 * (1 - (position[1] - 10) / (height - 20))
        volume = max(0, min(100, volume))
        self.value = int(volume)  # Convertido para int
        self.Refresh()
        wx.PostEvent(self.GetParent(), wx.CommandEvent(wx.EVT_SLIDER.typeId, self.GetId()))

    def GetValue(self):
        return self.value

class MusicPlayer(wx.Frame):
    def __init__(self, *args, **kw):
        super(MusicPlayer, self).__init__(*args, **kw)
        
        self.playlist = []
        self.intermission_audio = None
        self.is_paused = False
        self.is_playing = False
        self.shuffle_mode = False

        self.InitUI()
        
    def InitUI(self):
        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # Playlist box
        hbox_playlist = wx.BoxSizer(wx.HORIZONTAL)
        self.playlist_box = wx.ListBox(panel, size=(300, 300), style=wx.LB_SINGLE)
        hbox_playlist.Add(self.playlist_box, 1, wx.ALL | wx.EXPAND, 10)

        # Volume control
        self.volume_control = VolumeControl(panel)
        self.volume_control.Bind(wx.EVT_LEFT_DOWN, self.OnVolumeChange)  # Atualizado para EVT_LEFT_DOWN
        hbox_playlist.Add(self.volume_control, 0, wx.ALL, 10)

        vbox.Add(hbox_playlist, 1, wx.EXPAND)

        # Buttons
        hbox_controls = wx.BoxSizer(wx.HORIZONTAL)

        add_button = wx.Button(panel, label="⬆")
        add_button.Bind(wx.EVT_BUTTON, self.OnAddMusic)
        hbox_controls.Add(add_button, 0, wx.RIGHT, 5)

        intermission_button = wx.Button(panel, label="🄱")
        intermission_button.Bind(wx.EVT_BUTTON, self.OnSelectIntermission)
        hbox_controls.Add(intermission_button, 0, wx.RIGHT, 5)

        play_button = wx.Button(panel, label="▶")
        play_button.Bind(wx.EVT_BUTTON, self.OnPlay)
        hbox_controls.Add(play_button, 0, wx.RIGHT, 5)

        pause_button = wx.Button(panel, label="⏸️")
        pause_button.Bind(wx.EVT_BUTTON, self.OnPauseResume)
        hbox_controls.Add(pause_button, 0, wx.RIGHT, 5)

        stop_button = wx.Button(panel, label="⏹️")
        stop_button.Bind(wx.EVT_BUTTON, self.OnStop)
        hbox_controls.Add(stop_button, 0, wx.RIGHT, 5)

        shuffle_button = wx.Button(panel, label="🔀")
        shuffle_button.Bind(wx.EVT_BUTTON, self.OnToggleShuffle)
        hbox_controls.Add(shuffle_button, 0, wx.RIGHT, 5)

        vbox.Add(hbox_controls, 0, wx.ALL, 10)

        # Status label
        self.status_label = wx.StaticText(panel, label="Status: Parado")
        vbox.Add(self.status_label, 0, wx.ALL, 10)

        panel.SetSizer(vbox)
        self.SetSize((500, 400))
        self.SetTitle('Reprodutor de Música')
        self.Centre()

    def OnAddMusic(self, event):
        dlg = wx.FileDialog(self, "Escolha músicas", wildcard="MP3 files (*.mp3)|*.mp3", style=wx.FD_OPEN | wx.FD_MULTIPLE)
        if dlg.ShowModal() == wx.ID_CANCEL:
            return
        
        paths = dlg.GetPaths()
        for path in paths:
            if path not in self.playlist:
                self.playlist.append(path)
                self.playlist_box.Append(os.path.basename(path))
        
        dlg.Destroy()

    def OnSelectIntermission(self, event):
        dlg = wx.FileDialog(self, "Escolha o áudio de interlúdio", wildcard="MP3 files (*.mp3)|*.mp3", style=wx.FD_OPEN)
        if dlg.ShowModal() == wx.ID_CANCEL:
            return
        
        self.intermission_audio = dlg.GetPath()
        self.status_label.SetLabel(f"Interlúdio: {os.path.basename(self.intermission_audio)} selecionado")
        dlg.Destroy()

    def OnPlay(self, event):
        if not self.playlist or not self.intermission_audio:
            wx.MessageBox('Playlist ou Interlúdio não selecionado', 'Erro', wx.OK | wx.ICON_ERROR)
            return

        self.is_playing = True
        self.status_label.SetLabel("Status: Tocando")

        # Executa a reprodução em uma nova thread
        play_thread = Thread(target=self.PlayMusicSequence)
        play_thread.start()

    def OnPauseResume(self, event):
        if self.is_playing:
            if not self.is_paused:
                pygame.mixer.music.pause()
                self.status_label.SetLabel("Status: Pausado")
                self.is_paused = True
            else:
                pygame.mixer.music.unpause()
                self.status_label.SetLabel("Status: Tocando")
                self.is_paused = False

    def OnStop(self, event):
        pygame.mixer.music.stop()
        self.status_label.SetLabel("Status: Parado")
        self.is_playing = False

    def OnToggleShuffle(self, event):
        self.shuffle_mode = not self.shuffle_mode
        mode = "Aleatório" if self.shuffle_mode else "Ordem Normal"
        self.status_label.SetLabel(f"Modo: {mode}")

    def OnVolumeChange(self, event):
        volume = self.volume_control.GetValue()
        pygame.mixer.music.set_volume(volume / 100)

    def PlayMusicSequence(self):
        playlist = self.playlist[:]
        
        if self.shuffle_mode:
            random.shuffle(playlist)

        for i, song in enumerate(playlist):
            if not self.is_playing:  # Checa se foi interrompido
                break

            # Reproduz a música
            wx.CallAfter(self.status_label.SetLabel, f"Tocando: {os.path.basename(song)}")
            pygame.mixer.music.load(song)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
                if not self.is_playing:  # Checa se foi interrompido
                    return

            # Toca o interlúdio se não for a última música
            if i < len(playlist) - 1 and self.intermission_audio:
                wx.CallAfter(self.status_label.SetLabel, f"Tocando interlúdio: {os.path.basename(self.intermission_audio)}")
                pygame.mixer.music.load(self.intermission_audio)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                    if not self.is_playing:  # Checa se foi interrompido
                        return

        self.is_playing = False
        wx.CallAfter(self.status_label.SetLabel, "Status: Parado")

def main():
    app = wx.App()
    player = MusicPlayer(None)
    player.Show()
    app.MainLoop()

if __name__ == '__main__':
    main()
    app.MainLoop()
