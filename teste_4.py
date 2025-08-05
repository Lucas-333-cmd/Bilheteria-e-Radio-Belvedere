import os
import tkinter as tk
from datetime import datetime
import sqlite3
import xml.etree.ElementTree as ET
import pyautogui
import subprocess
from tkinter import messagebox, Tk, Label, PhotoImage, font
from openpyxl import Workbook, load_workbook

#--------------------S Q L--------------------
if not os.path.exists('relatorios'):
    os.makedirs('relatorios')


conn = sqlite3.connect('vendas.db')
cursor = conn.cursor()
cursor.execute('''
CREATE TABLE IF NOT EXISTS vendas 
    (id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT NOT NULL,
    horario TEXT NOT NULL,
    tipo_excursao TEXT NOT NULL,
    adultos INTEGER NOT NULL,
    criancas INTEGER NOT NULL,
    adegas INTEGER NOT NULL,
    dinheiro REAL NOT NULL DEFAULT 0.0,
    cartao REAL NOT NULL DEFAULT 0.0,
    pix REAL NOT NULL DEFAULT 0.0,
    vale REAL NOT NULL DEFAULT 0.0,
    valor_total REAL NOT NULL DEFAULT 0.0)
''')
conn.commit()

#--------------------X M L--------------------
def atualizar_xml():
    try:
        cursor.execute("SELECT * FROM vendas")
        vendas = cursor.fetchall()

        root = ET.Element("Vendas")
        for venda in vendas:
            registro = ET.SubElement(root, "Venda")
            ET.SubElement(registro, "Data").text = venda[1]
            ET.SubElement(registro, "Horario").text = venda[2]
            ET.SubElement(registro, "TipoExcursao").text = venda[3]
            ET.SubElement(registro, "Adultos").text = str(venda[4])
            ET.SubElement(registro, "Criancas").text = str(venda[5])
            ET.SubElement(registro, "Adegas").text = str(venda[6])
            ET.SubElement(registro, "Dinheiro").text = str(venda[7])
            ET.SubElement(registro, "Cartao").text = str(venda[8])
            ET.SubElement(registro, "Pix").text = str(venda[9])
            ET.SubElement(registro, "Vale").text = str(venda[10])
            ET.SubElement(registro, "ValorTotal").text = str(venda[11])

        tree = ET.ElementTree(root)
        tree.write("vendas.xml")
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao atualizar XML: {e}")


def salvar_relatorio_xlsx(data, horario, adultos, criancas, adegas, dinheiro, cartao, pix, vale, valor_total):
    # Define o caminho do arquivo Excel
    caminho_arquivo = 'relatorios/relatorio_turnos.xlsx'
    
    if not os.path.exists(caminho_arquivo):
        wb = Workbook()
        ws = wb.active
        ws.title = "Relatório de Turnos"
        # Define os cabeçalhos
        ws.append(["Data", "Horário", "Adultos", "Crianças", "Adegas", "Dinheiro", "Cartão", "PIX", "Vale", "Valor Total"])
        wb.save(caminho_arquivo)
    
    wb = load_workbook(caminho_arquivo)
    ws = wb.active
    nova_linha = [data, horario, adultos, criancas, adegas, dinheiro, cartao, pix, vale, valor_total]
    ws.append(nova_linha)
    wb.save(caminho_arquivo)
    wb.close()
    
def atualizar_xlsx(data, horario, adultos, criancas, adegas, dinheiro, cartao, pix, vale, valor_total):
    caminho_arquivo = 'relatorios/relatorio_turnos.xlsx'
    
    if not os.path.exists(caminho_arquivo):
        raise FileNotFoundError(f"O arquivo {caminho_arquivo} não existe.")

    wb = load_workbook(caminho_arquivo)
    ws = wb.active
    linha_encontrada = None
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] == data and row[1] == horario:
            linha_encontrada = row
            break

    if linha_encontrada:
        for row in ws.iter_rows(min_row=2):
            if row[0].value == data and row[1].value == horario:
                row[2].value = adultos
                row[3].value = criancas
                row[4].value = adegas
                row[5].value = dinheiro
                row[6].value = cartao
                row[7].value = pix
                row[8].value = vale
                row[9].value = valor_total
                break
    else:
        raise (f"Não foi possível encontrar uma entrada correspondente para {data} às {horario}.")

    wb.save(caminho_arquivo)
    wb.close()

#-------------P-R-O-G-R-A-M-A-----------------

class AplicacaoVendas:
    def __init__(self, root):
        self.root = root
        self.root.title("Bilheteria Belvedere")
        self.root.geometry("400x500")
        self.root.iconbitmap('ticket.ico')

        bg = PhotoImage(file="fundo.png")
        label1 = Label(root, image=bg)
        label1.place(x=0, y=0)
        label1.image = bg

        # Valores zerados ao iniciar
        self.data_var = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
        self.horario_var = tk.StringVar(value="09h")
        self.excursao_var = tk.StringVar(value="Normal")
        self.adultos_var = tk.IntVar()
        self.criancas_var = tk.IntVar()
        self.adegas_var = tk.IntVar()
        self.pagamento_var = tk.StringVar(value="Cartão")
        self.valor_total_var = tk.DoubleVar(value=0.00)
        self.total_dinheiro = 0.00
        self.total_pix = 0.00
        self.total_vale = 0.00

        self.criar_widgets()
        
        #Teclas de atalho
        self.root.bind('<Return>', lambda event: self.finalizar_venda())
        self.root.bind('<Control-z>', lambda event: self.desfazer_venda())
        self.root.bind('<Control-r>', lambda event: self.mostrar_relatorio())
        self.root.bind('<Control-c>', lambda event: self.mostrar_capacidade_visitantes())
        self.root.bind('<Control-f>', lambda event: self.fechar_turno())
        #F1 seleciona o modo de pagamento dinheiro, o F2, cartão, F3 pix, F4 vale
        self.root.bind('<F1>', lambda event: self.pagamento_var.set('Dinheiro'))
        self.root.bind('<F2>', lambda event: self.pagamento_var.set('Cartão'))
        self.root.bind('<F3>', lambda event: self.pagamento_var.set('Pix'))
        self.root.bind('<F4>', lambda event: self.pagamento_var.set('Vale'))
        #Do F5 ao F8, seleciona o modo de excursão normal, exc25, exc30, já pago 
        self.root.bind('<F5>', lambda event: self.excursao_var.set('Normal'))
        self.root.bind('<F6>', lambda event: self.excursao_var.set('EXC 25'))
        self.root.bind('<F7>', lambda event: self.excursao_var.set('EXC 30'))
        self.root.bind('<F8>', lambda event: self.excursao_var.set('Já Pago'))

        self.root.after(100, self.focar_adultos)

    def criar_widgets(self):
        tk.Entry(self.root, textvariable=self.data_var, width= 10).grid(row=0, column=1, sticky="w")
        
        #Botão do Rádio hehehe
        tk.Button(self.root, 
                  text= "♫",
                  font = font.Font(size = 14, weight = 'bold'),   
                  command = self.tocar_musica, 
                  bg = "#701670", 
                  fg = 'white',
                  relief = 'raised',
                  cursor= 'hand2',
                  takefocus= True,
                  activebackground= '#ae92bb').grid(row = 1, pady=0, padx = 0)

        horarios = ["09h", "10h", "11h", "12h", "13h", "14h", "15h", "16h"]
        tk.OptionMenu(self.root, 
                      self.horario_var, 
                      *horarios).grid(row=1, column=1, sticky="w")

        tk.Label(self.root, text="Tipo de Excursão:").grid(row=2, column=0, sticky="e")
        excursao_frame = tk.Frame(self.root)
        excursao_frame.grid(row=2, column=1, sticky="w")

        for tipo in ["Normal", "EXC 25", "EXC 30"]:
            tk.Radiobutton(excursao_frame, 
                           text=tipo, 
                           variable=self.excursao_var, 
                           value=tipo,
                           cursor= "hand2", 
                           takefocus=True).pack(side="left")

        tk.Label(self.root, text="Nº Adultos:").grid(row=3, column=0, sticky="e")
        self.adultos_entry = tk.Entry(self.root, 
                                      textvariable=self.adultos_var, 
                                      width=7, 
                                      relief = "sunken", 
                                      takefocus=True)
        self.adultos_entry.grid(row=3, column=1, sticky="w")

        tk.Label(self.root, text="Nº Crianças:").grid(row=4, column=0, sticky="e")
        tk.Entry(self.root, 
                 textvariable=self.criancas_var, 
                 width=7,
                 relief = "sunken", 
                 takefocus=True).grid(row=4, column=1, sticky="w")

        tk.Label(self.root, text="Nº Adegas:").grid(row=5, column=0, sticky="e")
        tk.Entry(self.root, 
                 textvariable=self.adegas_var,
                 width = 7,
                 relief = "sunken", 
                 takefocus=True).grid(row=5, column=1, sticky="w")

        tk.Label(self.root, text="Valor Total:").grid(row=6, column=0, sticky="e")
        tk.Entry(self.root, 
                 textvariable= self.valor_total_var, 
                 state='readonly', 
                 width = 7, 
                 takefocus=True).grid(row=6, column=1, sticky="w")

        tk.Label(self.root, text="Pagamento:", padx=5).grid(row=8, column=0, sticky="e")
        pagamento_frame = tk.Frame(self.root)
        pagamento_frame.grid(row=8, column=1, sticky="w")

        for forma in ["Dinheiro", "Cartão", "Pix", "Vale"]:
            tk.Radiobutton(pagamento_frame, 
                           text=forma, 
                           variable=self.pagamento_var, 
                           value=forma, 
                           cursor = 'hand2',
                           takefocus=True).pack(side="left")

        tk.Radiobutton(self.root, text = "Já Pago" , variable=self.excursao_var, value="Já Pago", cursor = 'hand2', takefocus=True).grid(row=3, column=1, sticky="e", padx=110)
        self.adultos_var.trace("w", lambda *args: self.atualizar_valor_total())
        self.criancas_var.trace("w", lambda *args: self.atualizar_valor_total())
        self.adegas_var.trace("w", lambda *args: self.atualizar_valor_total())
        self.excursao_var.trace("w", lambda *args: self.atualizar_valor_total())
        self.horario_var.trace("w", lambda *args: self.atualizar_capacidade())

        tk.Button(self.root, 
                  text= "Finalizar Venda", 
                  command=self.finalizar_venda, 
                  bg = '#711971', 
                  fg = 'white',
                  relief = 'raised',
                  cursor= 'hand2',
                  takefocus= True,
                  activebackground= '#ae92bb').grid(row=9, columnspan=2, pady=10)
        
        tk.Button(self.root, text="Desfazer Última Venda", 
                  command=self.desfazer_venda,
                  bg = '#872e87',
                  fg = 'white',
                  relief = 'raised',
                  cursor='hand2', 
                  takefocus=True,
                  activebackground= '#ae92bb').grid(row=10, columnspan=2, pady=10)
        
        tk.Button(self.root, text="Relatório", 
                  command=self.mostrar_relatorio,
                  bg = '#9e4a9e',
                  fg = 'white',
                  relief = 'raised', 
                  cursor = 'hand2',
                  takefocus=True,
                  activebackground= '#ae92bb').grid(row=11, columnspan=2, pady=10)
        
        '''tk.Button(self.root, text="Capacidade de Visitantes", 
                  command=self.mostrar_capacidade_visitantes,
                  bg = 'white',
                  fg = 'purple',
                  relief = 'raised',
                  cursor = 'hand2',
                  takefocus=True).grid(row=12, columnspan=2, pady=10)'''
        
        tk.Button(self.root, text="Fechar Turno", 
                  command=self.fechar_turno,
                  bg = '#be75be',
                  fg = 'white',
                  relief = 'raised',
                  cursor = 'hand2',
                  takefocus=True,
                  activebackground= '#ae92bb').grid(row=12, columnspan = 2, pady = 10)
        tk.Label(self.root, text= "Desenvolvido por Lucas Rebouças", padx = 5, fg = '#711971').grid(row= 14, columnspan= 2, pady= 10)

    def focar_adultos(self):
        self.adultos_entry.focus_set()
        pyautogui.hotkey('end')

    def tocar_musica(self):
        subprocess.Popen(['python', 'musica.py'])

    def finalizar_venda(self):
        pyautogui.hotkey('alt', 'tab')  # Troca de Janela

        try:
            data = self.data_var.get()
            horario = self.horario_var.get()
            tipo_excursao = self.excursao_var.get()
            adultos = int(self.adultos_var.get())
            criancas = int(self.criancas_var.get())
            adegas = int(self.adegas_var.get())
            valor_total = self.valor_total_var.get()
            pagamento = self.pagamento_var.get()

            if pagamento == "Dinheiro":
                dinheiro = valor_total
                cartao = 0.00
                pix = 0.00
                vale = 0.00

            elif pagamento == "Cartão":
                cartao = valor_total
                dinheiro = 0.00
                pix = 0.00
                vale = 0.00

            elif pagamento == "Pix":
                pix = valor_total
                cartao = 0.00
                dinheiro = 0.00
                vale = 0.00

            elif pagamento == "Vale":
                vale = valor_total
                cartao = 0.00
                pix = 0.00
                dinheiro = 0.00

            elif pagamento == "Já Pago":
                dinheiro, cartao, pix, vale = 0.00

#-AO FINALIZAR A VENDA ATUALIZA O BANCO DE DADOS-
            cursor.execute('''
            INSERT INTO vendas (data, 
                           horario, 
                           tipo_excursao,
                           adultos,
                           criancas,
                           adegas,
                           dinheiro,
                           cartao,
                           pix,
                           vale,
                           valor_total)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (data, horario, tipo_excursao, adultos, criancas, adegas, dinheiro, cartao, pix, vale, valor_total))
            conn.commit()
            
            atualizar_xml()
            self.atualizar_capacidade()

            self.data_var.set(datetime.now().strftime("%d/%m/%Y"))
            self.horario_var.set(horario)
            self.excursao_var.set("Normal")
            self.adultos_var.set(0)
            self.criancas_var.set(0)
            self.adegas_var.set(0)
            self.valor_total_var.set(0.00)
            self.pagamento_var.set("Cartão")

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao finalizar venda: {e}")

    def desfazer_venda(self):
        try:
            # Tenta deletar a última venda no banco de dados
            cursor.execute("DELETE FROM vendas WHERE id = (SELECT MAX(id) FROM vendas)")
            conn.commit()

            # Atualiza o XML e a capacidade após desfazer a venda
            atualizar_xml()
            self.atualizar_capacidade()
            messagebox.showinfo("Desfazer Venda", "Última venda desfeita com sucesso!")

            # Após desfazer a venda, executa a consulta para obter os dados atualizados
            cursor.execute(
                "SELECT data, horario, SUM(adultos), SUM(criancas), SUM(adegas), SUM(dinheiro), SUM(cartao), SUM(pix), SUM(vale), SUM(valor_total) "
                "FROM vendas WHERE data = ? GROUP BY horario", (self.data_var.get(),)
            )
            vendas_atualizadas = cursor.fetchall()

            # Atualiza o Excel com os dados modificados
            for venda in vendas_atualizadas:
                atualizar_xlsx(*venda)
            messagebox.showinfo("Cancelar Venda", "Venda cancelada e relatório atualizado com sucesso!")

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao desfazer venda: {e}")


    def mostrar_relatorio(self):
        relatorio = tk.Toplevel(self.root)
        relatorio.title("Relatório do Dia")

        headers = ["Horário", "Adultos", "Crianças", "Adegas", "Dinheiro", "Cartão", "Pix", "Vale", "Total"]
        for col, header in enumerate(headers):
            tk.Label(relatorio, text=header, font=("Arial", 10, "bold")).grid(row=0, column=col, padx=10, pady=5)

        # Consulta de dados de vendas do banco de dados
        cursor.execute('''
        SELECT horario, 
            SUM(adultos) AS total_adultos, 
            SUM(criancas) AS total_criancas, 
            SUM(adegas) AS total_adegas, 
            SUM(dinheiro) AS total_dinheiro, 
            SUM(cartao) AS total_cartao, 
            SUM(pix) AS total_pix, 
            SUM(vale) AS total_vale,           
            SUM(valor_total) AS total_geral
        FROM vendas
        WHERE data = ?
        GROUP BY horario
        ''', (self.data_var.get(),))

        vendas = cursor.fetchall()
        dinheiro_totais = 0.0
        cartao_totais = 0.0
        pix_totais = 0.0
        vale_totais = 0.0
        adultos_totais = 0
        criancas_totais = 0
        adegas_totais = 0


        if vendas:  
            for row_index, venda in enumerate(vendas, start=1):
                for col_index, valor in enumerate(venda):
                    if col_index in [1, 2, 3]:  # Índices das colunas de adultos, crianças e adegas
                        formatted_value = f"{int(valor)}" if valor is not None else "0"
                    elif col_index in [4, 5, 6, 7, 8]:  # Índices das colunas de dinheiro, cartão, pix, vale e total
                        formatted_value = f"{valor:.2f}" if valor is not None else "0.00"
                    else:
                        formatted_value = valor  # Para colunas que não precisam de formatação específica

                    tk.Label(relatorio, text=formatted_value).grid(row=row_index, column=col_index, padx=10, pady=5)

                adultos_totais += venda[1] if venda[1] is not None else 0
                criancas_totais += venda[2] if venda[2] is not None else 0
                adegas_totais += venda[3] if venda[3] is not None else 0
                dinheiro_totais += venda[4] if venda[4] is not None else 0.0
                cartao_totais += venda[5] if venda[5] is not None else 0.0
                pix_totais += venda[6] if venda[6] is not None else 0.0
                vale_totais += venda[7] if venda[7] is not None else 0.0

            last_row = row_index + 1
        else:
            tk.Label(relatorio, text="Nenhuma venda registrada no dia.", font=("Arial", 10, "italic")).grid(row=1, column=0, columnspan=len(headers), padx=10, pady=10)
            last_row = 2  
        tk.Button(relatorio, text="Fechar", command=relatorio.destroy).grid(row=last_row, column=0, columnspan=len(headers), pady=10)

        diretorio_relatorios = "relatorios"
        if not os.path.exists(diretorio_relatorios):
            os.makedirs(diretorio_relatorios)

        nome_arquivo = os.path.join(diretorio_relatorios, f"relatorio_pagamentos_visitantes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")

        # Criação do conteúdo do relatório
        relatorio_content = (
            f"Total de Dinheiro: {dinheiro_totais:.2f}\n"
            f"Total de Cartão: {cartao_totais:.2f}\n"
            f"Total de Pix: {pix_totais:.2f}\n"
            f"Total de Vale: {vale_totais:.2f}\n"
            f"Total de Adultos: {adultos_totais}\n"
            f"Total de Crianças: {criancas_totais}\n"
            f"Total de Adegas: {adegas_totais}\n"
            f"Total Geral: {dinheiro_totais + cartao_totais + pix_totais + vale_totais:.2f}"
        )


    def mostrar_capacidade_visitantes(self):
        # Implementação da exibição da capacidade de visitantes
        horario = self.horario_var.get()
        capacidade_visitantes = self.calcular_capacidade_visitantes(horario)
        capacidade_window = tk.Toplevel(self.root)
        capacidade_window.title(f"Capacidade de Visitantes - {horario}")

        capacidade_label = tk.Label(capacidade_window, text=capacidade_visitantes)
        capacidade_label.pack(padx=20, pady=20)

    def atualizar_valor_total(self):
        try:
            # Valores padrão dos ingressos
            valor_adulto = 50.0
            valor_crianca = 10.0
            valor_adega = 30.0

            # Valores das variáveis de controle
            adultos = int(self.adultos_var.get())
            criancas = int(self.criancas_var.get())
            adegas = int(self.adegas_var.get())
            tipo_excursao = self.excursao_var.get()

            # Ajusta os valores com base no tipo de excursão
            if tipo_excursao == "EXC 25":
                valor_adulto = 25.00
            elif tipo_excursao == "EXC 30":
                valor_adulto = 30.00
            elif tipo_excursao == "Já Pago":
                valor_adulto = 0.00
                valor_crianca = 0.00
                valor_adega = 0.00
                
            valor_total = float((adultos * valor_adulto) + (criancas * valor_crianca) + (adegas * valor_adega))
            self.valor_total_var.set(valor_total)
        except ValueError:
            self.valor_total_var.set(0.00)

    def calcular_capacidade_visitantes(self, horario):
            cursor.execute(
                "SELECT SUM(adultos + criancas) FROM vendas WHERE horario = ? AND data = ?",
                (horario, self.data_var.get())
            )
            total_visitantes = cursor.fetchone()[0] or 0
            return total_visitantes

    def atualizar_capacidade(self):
        visitantes_atual = self.calcular_capacidade_visitantes(self.horario_var.get())
        
        self.root.title(f"Bilheteria Belvedere - {visitantes_atual}/70")

    def fechar_turno(self):
        try:
            cursor.execute(
                "SELECT data, horario, SUM(adultos), SUM(criancas), SUM(adegas), SUM(dinheiro), SUM(cartao), SUM(pix), SUM(vale), SUM(valor_total) "
                "FROM vendas WHERE data = ? GROUP BY horario", (self.data_var.get(),)
            )
            vendas = cursor.fetchall()
            for venda in vendas:
                salvar_relatorio_xlsx(*venda)


            messagebox.showinfo("Fechar Turno", "Turno fechado com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao fechar turno: {e}")

root = tk.Tk()
AplicacaoVendas(root)
root.mainloop()
