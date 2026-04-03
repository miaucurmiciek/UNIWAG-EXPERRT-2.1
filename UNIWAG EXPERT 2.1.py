import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import serial
import serial.tools.list_ports
import socket
import threading
import datetime
import time
import json
import os
import webbrowser
import re

CONFIG_FILE = "terminal_config.json"

TRANSLATIONS = {
    'PL': {
        'title': " UNIWAG EXPERT v2.1 - terminal komunikacji z wagą ",
        'help_btn': "Pomoc (?)",
        'info_btn': "Informacje",
        'settings': "Ustawienia połączenia z wagą",
        'mode': "Tryb pracy:",
        'mode_serial': "Port RS-232 (połączenie bezpośrednie)",
        'mode_tcp': "TCP/IP Client (połączenie przez sieć)",
        'port': "Port:",
        'baud': "Baud:",
        'data': "Data:",
        'stop': "Stop:",
        'parity': "Parity:",
        'ip_addr': "Adres IP:",
        'tcp_port': "Port:",
        'auto_scan': "🔍 Auto-Skan parametrów transmisji",
        'stop_auto': "⏹ Zakończ autodetekcję",
        'connect': "Połącz",
        'disconnect': "Rozłącz",
        'logging': "Zapis do pliku",
        'enable_log': "Włącz zapis",
        'sending': "Wysyłanie",
        'eol': "Znak końca:",
        'send_btn': "Wyślij",
        'err_no_conn': "Brak połączenia!",
        'err_sel_port': "Wybierz port COM!",
        'conn_com': "Połączono COM: ",
        'conn_tcp': "Połączono TCP.",
        'conn_err': "Błąd połączenia: ",
        'disc_msg': "Rozłączono.",
        'scan_start_com': "Auto-Skan COM: testuję port ",
        'scan_start_tcp': "Auto-Skan TCP: łączę z ",
        'scan_err_ip': "Wpisz adres IP i port TCP!",
        'scan_err_port': "Numer portu TCP musi być liczbą!",
        'scan_status': "Skanowanie...",
        'candidate_found': "Znaleziono kandydata",
        'confirm_scan': "Czy parametry transmisji są poprawne?\nCzy próbka wygląda na dane z wagi?",
        'yes': "TAK – przyjmuję",
        'no': "NIE – szukaj dalej",
        'stop_btn': "Zakończ autodetekcję",
        'scan_finished': "Auto-Skan zakończony",
        'scan_applied_com': "Parametry COM ustawione automatycznie.",
        'scan_applied_tcp': "Połączenie TCP poprawne!",
        'scan_exhausted_com': "Wyczerpano kombinacje COM.",
        'scan_exhausted_tcp': "Dane nie wyglądają jak protokół wagowy.",
        'help_title': "Pomoc - UNIWAG EXPERT v2.1",
        'info_title': "Informacje o programie",
        'ver': "Wersja: 2.1",
        'brand_sub': "Terminal komunikacji wagowej",
    },
    'EN': {
        'title': " UNIWAG EXPERT v2.1 - scale communication terminal ",
        'help_btn': "Help (?)",
        'info_btn': "About",
        'settings': "Scale connection settings",
        'mode': "Operation Mode:",
        'mode_serial': "RS-232 Port (direct connection)",
        'mode_tcp': "TCP/IP Client (network connection)",
        'port': "Port:",
        'baud': "Baud:",
        'data': "Data:",
        'stop': "Stop:",
        'parity': "Parity:",
        'ip_addr': "IP Address:",
        'tcp_port': "Port:",
        'auto_scan': "🔍 Auto-Scan params",
        'stop_auto': "⏹ Stop auto-detect",
        'connect': "Connect",
        'disconnect': "Disconnect",
        'logging': "Save to file",
        'enable_log': "Enable log",
        'sending': "Sending",
        'eol': "End of line:",
        'send_btn': "Send",
        'err_no_conn': "No connection!",
        'err_sel_port': "Select COM port!",
        'conn_com': "Connected COM: ",
        'conn_tcp': "Connected TCP.",
        'conn_err': "Connection error: ",
        'disc_msg': "Disconnected.",
        'scan_start_com': "Auto-Scan COM: testing port ",
        'scan_start_tcp': "Auto-Scan TCP: connecting to ",
        'scan_err_ip': "Enter IP and TCP port!",
        'scan_err_port': "TCP port must be a number!",
        'scan_status': "Scanning...",
        'candidate_found': "Candidate found",
        'confirm_scan': "Are settings correct?\nDoes sample look like scale data?",
        'yes': "YES – accept",
        'no': "NO – look further",
        'stop_btn': "Stop detection",
        'scan_finished': "Auto-Scan finished",
        'scan_applied_com': "COM parameters set automatically.",
        'scan_applied_tcp': "TCP connection OK!",
        'scan_exhausted_com': "COM combinations exhausted.",
        'scan_exhausted_tcp': "Data doesn't look like scale protocol.",
        'help_title': "Help - UNIWAG EXPERT v2.1",
        'info_title': "About Program",
        'ver': "Version: 2.1",
        'brand_sub': "Scale connection terminal",
    },
    'DE': {
        'title': " UNIWAG EXPERT v2.1 - Waagen-Kommunikation ",
        'help_btn': "Hilfe (?)",
        'info_btn': "Info",
        'settings': "Verbindungseinstellungen",
        'mode': "Betriebsmodus:",
        'mode_serial': "RS-232 Port (Direktverbindung)",
        'mode_tcp': "TCP/IP Client (Netzwerkverbindung)",
        'port': "Port:",
        'baud': "Baudrate:",
        'data': "Datenbits:",
        'stop': "Stopbits:",
        'parity': "Parität:",
        'ip_addr': "IP-Adresse:",
        'tcp_port': "Port:",
        'auto_scan': "🔍 Auto-Scan",
        'stop_auto': "⏹ Stop",
        'connect': "Verbinden",
        'disconnect': "Trennen",
        'logging': "In Datei speichern",
        'enable_log': "Log aktivieren",
        'sending': "Senden",
        'eol': "Zeilenende:",
        'send_btn': "Absenden",
        'err_no_conn': "Keine Verbindung!",
        'err_sel_port': "COM-Port wählen!",
        'conn_com': "COM verbunden: ",
        'conn_tcp': "TCP verbunden.",
        'conn_err': "Verbindungsfehler: ",
        'disc_msg': "Getrennt.",
        'scan_start_com': "Auto-Scan COM: teste Port ",
        'scan_start_tcp': "Auto-Scan TCP: verbinde mit ",
        'scan_err_ip': "IP und TCP-Port eingeben!",
        'scan_err_port': "Port muss eine Nummer sein!",
        'scan_status': "Suche...",
        'candidate_found': "Kandidat gefunden",
        'confirm_scan': "Sind Einstellungen korrekt?\nSieht es nach Waagendaten aus?",
        'yes': "JA – Übernehmen",
        'no': "NEIN – Weitersuchen",
        'stop_btn': "Suche stoppen",
        'scan_finished': "Auto-Scan beendet",
        'scan_applied_com': "COM-Parameter automatisch gesetzt.",
        'scan_applied_tcp': "TCP Verbindung ok!",
        'scan_exhausted_com': "COM-Versuche erfolglos.",
        'scan_exhausted_tcp': "Daten ungültig.",
        'help_title': "Hilfe - UNIWAG EXPERT v2.1",
        'info_title': "Über das Programm",
        'ver': "Version: 2.1",
        'brand_sub': "Waagenterminal",
    },
    'FR': {
        'title': " UNIWAG EXPERT v2.1 - Terminal de balance ",
        'help_btn': "Aide (?)",
        'info_btn': "Infos",
        'settings': "Réglages de connexion",
        'mode': "Mode de fonctionnement:",
        'mode_serial': "Port RS-232 (Direct)",
        'mode_tcp': "Client TCP/IP (Réseau)",
        'port': "Port:",
        'baud': "Baud:",
        'data': "Données:",
        'stop': "Stop:",
        'parity': "Parité:",
        'ip_addr': "Adresse IP:",
        'tcp_port': "Port:",
        'auto_scan': "🔍 Auto-Scan",
        'stop_auto': "⏹ Arrêter",
        'connect': "Connecter",
        'disconnect': "Déconnecter",
        'logging': "Journalisation",
        'enable_log': "Activer",
        'sending': "Envoi",
        'eol': "Fin de ligne:",
        'send_btn': "Envoyer",
        'err_no_conn': "Pas de connexion!",
        'err_sel_port': "Choisir port COM!",
        'conn_com': "COM connecté: ",
        'conn_tcp': "TCP connecté.",
        'conn_err': "Erreur de connexion: ",
        'disc_msg': "Déconnecté.",
        'scan_start_com': "Auto-Scan COM: test port ",
        'scan_start_tcp': "Auto-Scan TCP: connecte à ",
        'scan_err_ip': "Entrer IP et Port!",
        'scan_err_port': "Le port doit être un nombre!",
        'scan_status': "Recherche...",
        'candidate_found': "Candidat trouvé",
        'confirm_scan': "Paramètres corrects?\nRessemble à une balance?",
        'yes': "OUI – accepter",
        'no': "NON – continuer",
        'stop_btn': "Arrêter",
        'scan_finished': "Auto-Scan fini",
        'scan_applied_com': "Paramètres COM auto.",
        'scan_applied_tcp': "Connexion TCP OK!",
        'scan_exhausted_com': "Epuisement des tests COM.",
        'scan_exhausted_tcp': "Pas de données balance.",
        'help_title': "Aide - UNIWAG EXPERT v2.1",
        'info_title': "À propos",
        'ver': "Version: 2.1",
        'brand_sub': "Terminal balance",
    },
    'IT': {
        'title': " UNIWAG EXPERT v2.1 - Terminale per bilance ",
        'help_btn': "Aiuto (?)",
        'info_btn': "Info",
        'settings': "Impostazioni connessione",
        'mode': "Modalità operativa:",
        'mode_serial': "Porta RS-232 (Diretta)",
        'mode_tcp': "TCP/IP Client (Rete)",
        'port': "Porta:",
        'baud': "Baud:",
        'data': "Dati:",
        'stop': "Stop:",
        'parity': "Parità:",
        'ip_addr': "Indirizzo IP:",
        'tcp_port': "Porta:",
        'auto_scan': "🔍 Auto-Scan",
        'stop_auto': "⏹ Ferma",
        'connect': "Connetti",
        'disconnect': "Disconnetti",
        'logging': "Salva su file",
        'enable_log': "Abilita log",
        'sending': "Invio",
        'eol': "Fine riga:",
        'send_btn': "Invia",
        'err_no_conn': "Senza connessione!",
        'err_sel_port': "Scegli porta COM!",
        'conn_com': "COM connesso: ",
        'conn_tcp': "TCP connesso.",
        'conn_err': "Errore connessione: ",
        'disc_msg': "Disconnesso.",
        'scan_start_com': "Auto-Scan COM: test porta ",
        'scan_start_tcp': "Auto-Scan TCP: connect to ",
        'scan_err_ip': "Inserisci IP e Porta!",
        'scan_err_port': "Porta deve essere un numero!",
        'scan_status': "Scansione...",
        'candidate_found': "Candidato trovato",
        'confirm_scan': "Impostazioni corrette?\nSembra una bilancia?",
        'yes': "SI – accetta",
        'no': "NO – avanti",
        'stop_btn': "Ferma",
        'scan_finished': "Auto-Scan finito",
        'scan_applied_com': "Parametri COM impostati.",
        'scan_applied_tcp': "Connessione TCP OK!",
        'scan_exhausted_com': "Nessun risultato COM.",
        'scan_exhausted_tcp': "Dati non validi.",
        'help_title': "Aiuto - UNIWAG EXPERT v2.1",
        'info_title': "Informazioni",
        'ver': "Versione: 2.1",
        'brand_sub': "Terminale bilancia",
    },
    'RU': {
        'title': " UNIWAG EXPERT v2.1 - терминал весов ",
        'help_btn': "Помощь (?)",
        'info_btn': "О программе",
        'settings': "Настройки подключения",
        'mode': "Режим работы:",
        'mode_serial': "RS-232 порт (прямой)",
        'mode_tcp': "TCP/IP Клиент (сеть)",
        'port': "Порт:",
        'baud': "Бод:",
        'data': "Данные:",
        'stop': "Стоп:",
        'parity': "Четность:",
        'ip_addr': "IP адрес:",
        'tcp_port': "Порт:",
        'auto_scan': "🔍 Автосканирование",
        'stop_auto': "⏹ Стоп",
        'connect': "Подключить",
        'disconnect': "Отключить",
        'logging': "Запись в файл",
        'enable_log': "Лог вкл",
        'sending': "Отправка",
        'eol': "Конец строки:",
        'send_btn': "Отправить",
        'err_no_conn': "Нет связи!",
        'err_sel_port': "Выберите COM порт!",
        'conn_com': "COM подключен: ",
        'conn_tcp': "TCP подключен.",
        'conn_err': "Ошибка связи: ",
        'disc_msg': "Отключено.",
        'scan_start_com': "Автоскан COM: порт ",
        'scan_start_tcp': "Автоскан TCP: соединение с ",
        'scan_err_ip': "Введите IP и порт!",
        'scan_err_port': "Порт должен быть числом!",
        'scan_status': "Поиск...",
        'candidate_found': "Найден вариант",
        'confirm_scan': "Настройки верны?\nПохоже на данные с весов?",
        'yes': "ДА – принять",
        'no': "НЕТ – дальше",
        'stop_btn': "Прервать",
        'scan_finished': "Автоскан завершен",
        'scan_applied_com': "COM-параметры установлены.",
        'scan_applied_tcp': "TCP соединение ок!",
        'scan_exhausted_com': "Варианты COM исчерпаны.",
        'scan_exhausted_tcp': "Данные не от весов.",
        'help_title': "Помощь - UNIWAG EXPERT v2.1",
        'info_title': "О программе",
        'ver': "Версия: 2.1",
        'brand_sub': "Весовой терминал",
    }
}

class SerialTerminalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(" UNIWAG EXPERT v2.1 - terminal do kontroli komunikacji z wagą ")
        self.root.geometry("700x820") # Lekko zwiększona wysokość
        
        # --- ZMIENNE ---
        self.ser = None
        self.sock = None
        self.is_connected = False
        self.tcp_buffer = "" 
        
        self.logging_enabled = tk.BooleanVar(value=False)
        self.log_file_path = tk.StringVar(value="")
        self.connection_mode = tk.StringVar(value="SERIAL")
        self.eol_mode = tk.StringVar(value="CR+LF")
        
        self.ip_var = tk.StringVar(value="192.168.1.100")
        self.port_var = tk.StringVar(value="8080")
        self.current_lang = 'PL'
        
        # --- 0. MAŁY NAGŁÓWEK (Tylko przyciski Info/Pomoc + Języki) ---
        header_frame = ttk.Frame(root)
        header_frame.pack(side="top", fill="x", padx=10, pady=5)
        
        # Przyciski języków z flagami emoji i kodem kraju
        lang_frame = ttk.Frame(header_frame)
        lang_frame.pack(side="left")
        
        # Lista języków: (Flaga, Kod wyboru)
        langs = [('🇵🇱 PL', 'PL'), ('🇬🇧 EN', 'EN'), ('🇩🇪 DE', 'DE'), ('🇫🇷 FR', 'FR'), ('🇮🇹 IT', 'IT'), ('🇷🇺 RU', 'RU')]
        for label_text, code in langs:
            btn = tk.Button(lang_frame, text=label_text, font=("Arial", 10, "bold"), width=6,
                            command=lambda c=code: self.set_language(c), relief="flat", bg="#fcfcfc")
            btn.pack(side="left", padx=2)

        self.btn_help = ttk.Button(header_frame, text="Pomoc (?)", width=12, command=self.show_help)
        self.btn_help.pack(side="right", padx=2)
        self.btn_info = ttk.Button(header_frame, text="Informacje", width=12, command=self.show_info)
        self.btn_info.pack(side="right", padx=2)


        # --- 1. USTAWIENIA (Główna ramka) ---
        self.settings_frame = ttk.LabelFrame(root, text="Ustawienia połączenia z wagą")
        self.settings_frame.pack(fill="x", padx=10, pady=5)
        
        # GÓRNY RZĄD W RAMCE: LEWA (Tryby) / PRAWA (Logo)
        top_settings_row = ttk.Frame(self.settings_frame)
        top_settings_row.pack(fill="x", padx=5, pady=5)

        # A) LEWA STRONA: Wybór trybu
        mode_frame = ttk.Frame(top_settings_row)
        mode_frame.pack(side="left", anchor="nw", padx=5, pady=10)
        
        self.lbl_mode_title = ttk.Label(mode_frame, text="Tryb pracy:")
        self.lbl_mode_title.pack(anchor="w", padx=5)
        self.rb_serial = ttk.Radiobutton(mode_frame, text="Port RS-232 (połączenie bezpośrednie)", variable=self.connection_mode, 
                        value="SERIAL", command=self.update_settings_visibility)
        self.rb_serial.pack(anchor="w", padx=10)
        self.rb_tcp = ttk.Radiobutton(mode_frame, text="TCP/IP Client (połączenie przez sieć)", variable=self.connection_mode, 
                        value="TCP", command=self.update_settings_visibility)
        self.rb_tcp.pack(anchor="w", padx=10)

        # B) PRAWA STRONA: LOGO I LINK
        branding_frame = tk.Frame(top_settings_row)
        branding_frame.pack(side="right", anchor="ne", padx=15)

        # ZMIANA: Czcionka powiększona do 36
        self.lbl_brand = tk.Label(branding_frame, text="UNIWAG", font=("Arial", 44, "bold"), fg="#2c3e50")
        self.lbl_brand.pack(side="top", anchor="e")

        self.lbl_link = tk.Label(branding_frame, text="www.uniwag.pl", fg="blue", cursor="hand2", font=("Arial", 15))
        self.lbl_link.pack(side="top", anchor="e")
        self.lbl_link.bind("<Button-1>", lambda e: self.open_website("http://www.uniwag.pl"))


        # --- Konfiguracja szczegółowa ---
        
        # PANEL SERIAL
        self.frame_serial = ttk.Frame(self.settings_frame)
        self.frame_serial.pack(fill="x", padx=5, pady=5)

        row1_s = ttk.Frame(self.frame_serial)
        row1_s.pack(fill="x", padx=5, pady=2)
        self.lbl_port = ttk.Label(row1_s, text="Port:")
        self.lbl_port.pack(side="left", padx=2)
        self.port_combobox = ttk.Combobox(row1_s, width=25)
        self.port_combobox.pack(side="left", padx=5)
        ttk.Button(row1_s, text="⟳", width=3, command=self.refresh_ports).pack(side="left", padx=2)
        self.lbl_baud = ttk.Label(row1_s, text="Baud:")
        self.lbl_baud.pack(side="left", padx=10)
        self.baud_combobox = ttk.Combobox(row1_s, width=10, values=[
            1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200, 230400
        ])
        self.baud_combobox.pack(side="left", padx=5)

        row2_s = ttk.Frame(self.frame_serial)
        row2_s.pack(fill="x", padx=5, pady=5)
        self.lbl_data = ttk.Label(row2_s, text="Data:")
        self.lbl_data.pack(side="left", padx=2)
        self.databits_combo = ttk.Combobox(row2_s, width=5, state="readonly", values=[5, 6, 7, 8])
        self.databits_combo.current(3)
        self.databits_combo.pack(side="left", padx=5)
        self.lbl_stop = ttk.Label(row2_s, text="Stop:")
        self.lbl_stop.pack(side="left", padx=5)
        self.stopbits_combo = ttk.Combobox(row2_s, width=5, state="readonly", values=["1", "1.5", "2"])
        self.stopbits_combo.current(0)
        self.stopbits_combo.pack(side="left", padx=5)
        self.lbl_parity = ttk.Label(row2_s, text="Parity:")
        self.lbl_parity.pack(side="left", padx=5)
        self.parity_combo = ttk.Combobox(row2_s, width=10, state="readonly", values=[
            "None", "Even", "Odd", "Mark", "Space"
        ])
        self.parity_combo.current(0)
        self.parity_combo.pack(side="left", padx=5)

        # PANEL TCP
        self.frame_tcp = ttk.Frame(self.settings_frame)
        row1_t = ttk.Frame(self.frame_tcp)
        row1_t.pack(fill="x", padx=5, pady=10)
        self.lbl_ip = ttk.Label(row1_t, text="Adres IP:")
        self.lbl_ip.pack(side="left", padx=2)
        self.entry_ip = ttk.Entry(row1_t, width=20, textvariable=self.ip_var)
        self.entry_ip.pack(side="left", padx=5)
        self.lbl_tcp_port = ttk.Label(row1_t, text="Port:")
        self.lbl_tcp_port.pack(side="left", padx=10)
        self.entry_port = ttk.Entry(row1_t, width=10, textvariable=self.port_var)
        self.entry_port.pack(side="left", padx=5)

        # RAMKA AUTO-SKAN (wspólna dla COM i TCP – zawsze widoczna)
        autoscan_frame = ttk.Frame(self.settings_frame)
        autoscan_frame.pack(fill="x", padx=5, pady=(0, 4))
        self.btn_auto = ttk.Button(autoscan_frame, text="🔍  Auto-Skan parametrów transmisji",
                                   command=self.start_auto_detect)
        self.btn_auto.pack(side="left", padx=5)
        self.btn_stop_auto = ttk.Button(autoscan_frame, text="⏹  Zakończ autodetekcję",
                                        command=self.stop_auto_detect, state="disabled")
        self.btn_stop_auto.pack(side="left", padx=5)
        self.lbl_auto_status = ttk.Label(autoscan_frame, text="", foreground="gray")
        self.lbl_auto_status.pack(side="left", padx=10)

        # Przycisk POŁĄCZ
        self.btn_connect = ttk.Button(self.settings_frame, text="Połącz", command=self.toggle_connection)
        self.btn_connect.pack(side="bottom", anchor="e", padx=10, pady=10)


        # --- 2. LOGOWANIE ---
        self.log_frame = ttk.LabelFrame(root, text="Zapis do pliku")
        self.log_frame.pack(fill="x", padx=10, pady=5)
        self.chk_log = ttk.Checkbutton(self.log_frame, text="Włącz zapis", variable=self.logging_enabled)
        self.chk_log.pack(side="left", padx=5)
        self.entry_log_path = ttk.Entry(self.log_frame, textvariable=self.log_file_path)
        self.entry_log_path.pack(side="left", fill="x", expand=True, padx=5)
        self.btn_browse = ttk.Button(self.log_frame, text="...", width=3, command=self.browse_file)
        self.btn_browse.pack(side="left", padx=5)

        self.refresh_ports()

        # --- 3. TERMINAL ---
        self.text_area = scrolledtext.ScrolledText(root, state='disabled', height=15)
        self.text_area.pack(fill="both", expand=True, padx=10, pady=5)
        self.text_area.tag_config('tx', foreground='blue')
        self.text_area.tag_config('rx', foreground='green')
        self.text_area.tag_config('sys', foreground='gray')
        self.text_area.tag_config('err', foreground='red')

        # --- 4. WYSYŁANIE ---
        self.input_frame = ttk.LabelFrame(root, text="Wysyłanie")
        self.input_frame.pack(fill="x", padx=10, pady=10)
        
        eol_frame = ttk.Frame(self.input_frame)
        eol_frame.pack(side="right", padx=5)
        self.lbl_eol = ttk.Label(eol_frame, text="Znak końca:")
        self.lbl_eol.pack(side="left")
        self.combo_eol = ttk.Combobox(eol_frame, width=8, textvariable=self.eol_mode, state="readonly", 
                                      values=["None", "LF", "CR", "CR+LF"])
        self.combo_eol.pack(side="left", padx=5)
        
        self.btn_send = ttk.Button(self.input_frame, text="Wyślij", command=self.send_data)
        self.btn_send.pack(side="right", padx=5)
        
        self.entry_cmd = ttk.Entry(self.input_frame)
        self.entry_cmd.pack(side="left", fill="x", expand=True, padx=5)
        self.entry_cmd.bind('<Return>', lambda event: self.send_data())

        self.load_config()
        self.set_language(self.current_lang) # Inicjalizacja języka
        self.update_settings_visibility()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # --- FUNKCJE ---
    def set_language(self, lang_code):
        self.current_lang = lang_code
        t = TRANSLATIONS.get(lang_code, TRANSLATIONS['EN'])
        
        # Aktualizacja tekstów w interfejsie
        self.root.title(t['title'])
        self.btn_help.config(text=t['help_btn'])
        self.btn_info.config(text=t['info_btn'])
        self.settings_frame.config(text=t['settings'])
        self.lbl_mode_title.config(text=t['mode'])
        self.rb_serial.config(text=t['mode_serial'])
        self.rb_tcp.config(text=t['mode_tcp'])
        
        self.lbl_port.config(text=t['port'])
        self.lbl_baud.config(text=t['baud'])
        self.lbl_data.config(text=t['data'])
        self.lbl_stop.config(text=t['stop'])
        self.lbl_parity.config(text=t['parity'])
        
        self.lbl_ip.config(text=t['ip_addr'])
        self.lbl_tcp_port.config(text=t['tcp_port'])
        
        self.btn_auto.config(text=t['auto_scan'])
        self.btn_stop_auto.config(text=t['stop_auto'])
        
        if not self.is_connected:
            self.btn_connect.config(text=t['connect'])
        else:
            self.btn_connect.config(text=t['disconnect'])
            
        self.log_frame.config(text=t['logging'])
        self.chk_log.config(text=t['enable_log'])
        
        self.input_frame.config(text=t['sending'])
        self.lbl_eol.config(text=t['eol'])
        self.btn_send.config(text=t['send_btn'])

    def open_website(self, url):
        webbrowser.open_new(url)

    def show_info(self):
        # Tworzymy własne okienko zamiast standardowego messageboxa
        info_window = tk.Toplevel(self.root)
        info_window.title("Informacje o programie")
        info_window.geometry("450x350")
        info_window.resizable(False, False)
        
        # Ustawienie okna na środku względem rodzica (opcjonalne, dla estetyki)
        # Pobieramy pozycję głównego okna
        root_x = self.root.winfo_x()
        root_y = self.root.winfo_y()
        root_w = self.root.winfo_width()
        root_h = self.root.winfo_height()
        
        # Obliczamy środek
        x = root_x + (root_w // 2) - 200 # 200 to połowa szerokości nowego okna (400)
        y = root_y + (root_h // 2) - 150 # 150 to połowa wysokości nowego okna (300)
        
        info_window.geometry(f"+{x}+{y}")

        lbl_header = tk.Label(info_window, text="", justify="center", font=("Arial", 10))
        lbl_header.pack(pady=(20, 10))

        lbl_www = tk.Label(info_window, text="www.uniwag.pl", fg="blue", cursor="hand2", font=("Arial", 10, "underline"))
        lbl_www.pack()
        lbl_www.bind("<Button-1>", lambda e: webbrowser.open_new("http://www.uniwag.pl"))

        lbl_email = tk.Label(info_window, text="firma@uniwag.com.pl", fg="blue", cursor="hand2", font=("Arial", 10, "underline"))
        lbl_email.pack(pady=5)
        lbl_email.bind("<Button-1>", lambda e: webbrowser.open_new("mailto:firma@uniwag.com.pl"))

        # Przycisk Zamknij
        btn_ok = ttk.Button(info_window, text="OK", command=info_window.destroy)
        btn_ok.pack(pady=20)
        
        # Aktualizacja tekstów w oknie info
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
        info_window.title(t['info_title'])
        header_text = f"Terminal UNIWAG EXPERT {t['ver']}\n{t['brand_sub']}\nUNIWAG Andrzej Starzyk\nul. Półłanki 31A\n30-740 Kraków\nPOLAND\ntel. +48 12 412 91 14"
        lbl_header.config(text=header_text)
        
        # Upewniamy się, że to okno jest na wierzchu i blokuje główne okno do czasu zamknięcia
        info_window.transient(self.root)
        info_window.grab_set()
        # info_window.wait_window() # Opcjonalne, jeśli chcemy wstrzymać działanie głównego okna

    def show_help(self):
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
        help_texts = {
            'PL': (
                "SZYBKA POMOC  -  UNIWAG EXPERT v2.1\n"
                "============================================\n\n"
                "[RS-232 / port COM]\n"
                "  1. Wybierz port COM z listy (przycisk Odswiez).\n"
                "  2. Ustaw parametry: Baud / Data bits / Parity / Stop bits.\n"
                "  3. Kliknij 'Polacz'.\n"
                "  4. Jezeli waga nie odpowiada - sprawdz 'Znak konca'.\n\n"
                "[TCP/IP]\n"
                "  1. Wpisz adres IP i numer portu TCP urzadzenia.\n"
                "  2. Kliknij 'Polacz'.\n\n"
                "[AUTO-SKAN]\n"
                "  Dostepny w obu trybach. Automatycznie wykrywa parametry wag:\n"
                "  DiniArgeo, Rhewa, Rinstrum, Yaohua, AXIS, Radwag i inne."
            ),
            'EN': (
                "QUICK HELP  -  UNIWAG EXPERT v2.1\n"
                "============================================\n\n"
                "[RS-232 / COM port]\n"
                "  1. Select COM port from list (Refresh button).\n"
                "  2. Set parameters: Baud / Data bits / Parity / Stop bits.\n"
                "  3. Click 'Connect'.\n"
                "  4. If scale doesn't respond - check 'End of line'.\n\n"
                "[TCP/IP]\n"
                "  1. Enter IP address and TCP port of the device.\n"
                "  2. Click 'Connect'.\n\n"
                "[AUTO-SCAN]\n"
                "  Available in both modes. Auto-detects scale protocols:\n"
                "  DiniArgeo, Rhewa, Rinstrum, Yaohua, AXIS, Radwag and others."
            ),
            'DE': (
                "SCHNELLE HILFE  -  UNIWAG EXPERT v2.1\n"
                "============================================\n\n"
                "[RS-232 / COM-Port]\n"
                "  1. COM-Port auswählen (Aktualisieren-Button).\n"
                "  2. Baud / Datenbits / Parität / Stoppbits einstellen.\n"
                "  3. 'Verbinden' klicken.\n\n"
                "[TCP/IP]\n"
                "  1. IP-Adresse und TCP-Port eingeben.\n"
                "  2. 'Verbinden' klicken.\n\n"
                "[AUTO-SCAN]\n"
                "  Automatische Erkennung von Waagen-Protokollen:\n"
                "  DiniArgeo, Rhewa, Rinstrum, AXIS, Radwag u.a."
            ),
            'FR': (
                "AIDE RAPIDE  -  UNIWAG EXPERT v2.1\n"
                "============================================\n\n"
                "[RS-232 / Port COM]\n"
                "  1. Choisir port COM (Bouton Rafraîchir).\n"
                "  2. Réglages: Baud / bits de données / Parité / bits de stop.\n"
                "  3. Cliquer sur 'Connecter'.\n\n"
                "[TCP/IP]\n"
                "  1. Entrer l'adresse IP et le port TCP.\n"
                "  2. Cliquer sur 'Connecter'.\n\n"
                "[AUTO-SCAN]\n"
                "  Détection automatique des protocoles de balance:\n"
                "  DiniArgeo, Rhewa, Rinstrum, AXIS, Radwag et autres."
            ),
            'IT': (
                "AIUTO RAPIDO  -  UNIWAG EXPERT v2.1\n"
                "============================================\n\n"
                "[RS-232 / porta COM]\n"
                "  1. Scegliere porta COM (Tasto Aggiorna).\n"
                "  2. Impostazioni: Baud / bit dati / Parità / bit stop.\n"
                "  3. Cliccare 'Connetti'.\n\n"
                "[TCP/IP]\n"
                "  1. Inserire indirizzo IP e porta TCP.\n"
                "  2. Cliccare 'Connetti'.\n\n"
                "[AUTO-SCAN]\n"
                "  Rilevamento automatico protocolli bilancia:\n"
                "  DiniArgeo, Rhewa, Rinstrum, AXIS, Radwag e altri."
            ),
            'RU': (
                "ПОМОЩЬ  -  UNIWAG EXPERT v2.1\n"
                "============================================\n\n"
                "[RS-232 / COM порт]\n"
                "  1. Выберите COM порт (кнопка Обновить).\n"
                "  2. Укажите: Бод / Биты данных / Четность / Стоп биты.\n"
                "  3. Нажмите 'Подключить'.\n\n"
                "[TCP/IP]\n"
                "  1. Введите IP адрес и TCP порт устройства.\n"
                "  2. Нажмите 'Подключить'.\n\n"
                "[AUTO-SCAN]\n"
                "  Автопоиск протоколов весоизмерительных приборов:\n"
                "  DiniArgeo, Rhewa, Rinstrum, Yaohua, AXIS, Radwag и др."
            )
        }
        msg = help_texts.get(self.current_lang, help_texts['EN'])
        messagebox.showinfo(t['help_title'], msg)

    # --- LOGIKA SYSTEMOWA ---
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                self.connection_mode.set(config.get("mode", "SERIAL"))
                self.ip_var.set(config.get("ip", "192.168.1.100"))
                self.port_var.set(config.get("port", "8080"))
                self.baud_combobox.set(config.get("baud", "115200"))
                self.eol_mode.set(config.get("eol", "CR+LF"))
                self.current_lang = config.get("lang", "PL")
                self.log_message("Config loaded.", 'sys', save_to_file=False)
            except Exception: pass
        else:
             self.baud_combobox.current(7)

    def save_config(self):
        config = {
            "mode": self.connection_mode.get(),
            "ip": self.ip_var.get(),
            "port": self.port_var.get(),
            "baud": self.baud_combobox.get(),
            "eol": self.eol_mode.get(),
            "lang": self.current_lang
        }
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config, f, indent=4)
        except Exception: pass

    def update_settings_visibility(self):
        mode = self.connection_mode.get()
        if mode == "SERIAL":
            self.frame_tcp.pack_forget()
            self.frame_serial.pack(fill="x", padx=5, pady=2)
        else:
            self.frame_serial.pack_forget()
            self.frame_tcp.pack(fill="x", padx=5, pady=2)

    def refresh_ports(self):
        ports = serial.tools.list_ports.comports()
        port_list = [f"{p.device} - {p.description}" for p in ports]
        self.port_combobox['values'] = port_list
        if port_list:
            self.port_combobox.current(0)

    def browse_file(self):
        default_name = f"log_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.txt"
        filename = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=default_name)
        if filename:
            self.log_file_path.set(filename)
            self.logging_enabled.set(True)

    def log_message(self, message, tag='sys', save_to_file=True):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        clean_msg = message.rstrip()
        
        if tag == 'tx':
            clean_msg = clean_msg.replace('\r', '<CR>').replace('\n', '<LF>')
            
        full_msg = f"[{timestamp}] {clean_msg}\n"
        
        self.text_area.configure(state='normal')
        self.text_area.insert(tk.END, full_msg, tag)
        self.text_area.see(tk.END)
        self.text_area.configure(state='disabled')
        
        if save_to_file and self.logging_enabled.get():
            path = self.log_file_path.get()
            if path:
                try:
                    with open(path, "a", encoding="utf-8") as f:
                        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        f.write(f"[{ts}] {clean_msg}\n")
                except Exception: pass

    # --- KOMUNIKACJA ---
    def toggle_connection(self):
        if not self.is_connected:
            self.connect()
        else:
            self.disconnect()

    def connect(self):
        mode = self.connection_mode.get()
        self.tcp_buffer = ""
        try:
            if mode == "SERIAL":
                selection = self.port_combobox.get()
                if not selection:
                    messagebox.showwarning("Błąd", "Wybierz port COM!")
                    return
                port_name = selection.split(' - ')[0]
                
                parity_map = {"None": serial.PARITY_NONE, "Even": serial.PARITY_EVEN,
                               "Odd": serial.PARITY_ODD, "Mark": serial.PARITY_MARK,
                               "Space": serial.PARITY_SPACE}
                stopbits_map = {"1": serial.STOPBITS_ONE, "1.5": serial.STOPBITS_ONE_POINT_FIVE,
                                "2": serial.STOPBITS_TWO}
                self.ser = serial.Serial(
                    port=port_name,
                    baudrate=int(self.baud_combobox.get()),
                    bytesize=int(self.databits_combo.get()),
                    parity=parity_map.get(self.parity_combo.get(), serial.PARITY_NONE),
                    stopbits=stopbits_map.get(self.stopbits_combo.get(), serial.STOPBITS_ONE),
                    timeout=0.1
                )
                self.log_message(f"Połączono COM: {port_name}", 'sys')

            elif mode == "TCP":
                ip = self.ip_var.get()
                port = int(self.port_var.get())
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.settimeout(3.0)
                self.log_message(f"Łączenie TCP z {ip}:{port}...", 'sys')
                self.sock.connect((ip, port))
                self.sock.settimeout(None)
                self.log_message("Połączono TCP.", 'sys')

            self.is_connected = True
            self.btn_connect.config(text="Rozłącz")
            self.thread = threading.Thread(target=self.read_loop, daemon=True)
            self.thread.start()

        except Exception as e:
            t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
            self.log_message(f"{t['conn_err']}{e}", 'err')
            self.disconnect()

    def disconnect(self):
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
        self.is_connected = False
        if self.ser: 
            try: self.ser.close()
            except: pass
        if self.sock:
            try: self.sock.close()
            except: pass
        self.ser = None
        self.sock = None
        self.btn_connect.config(text=t['connect'])
        self.log_message(t['disc_msg'], 'sys')

    def send_data(self):
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
        if not self.is_connected:
            self.log_message(t['err_no_conn'], 'err', save_to_file=False)
            return
        
        raw_cmd = self.entry_cmd.get()
        eol_selection = self.eol_mode.get()
        eol_char = ""
        if eol_selection == "LF": eol_char = "\n"
        elif eol_selection == "CR": eol_char = "\r"
        elif eol_selection == "CR+LF": eol_char = "\r\n"
        
        data_to_send = raw_cmd + eol_char
        if data_to_send:
            try:
                msg_bytes = data_to_send.encode('utf-8')
                if self.connection_mode.get() == "SERIAL" and self.ser:
                    self.ser.write(msg_bytes)
                elif self.connection_mode.get() == "TCP" and self.sock:
                    self.sock.sendall(msg_bytes)
                
                self.log_message(f"TY: {data_to_send}", 'tx')
                self.entry_cmd.delete(0, tk.END)
            except Exception as e:
                self.log_message(f"Błąd TX: {e}", 'err')
                self.disconnect()

    def read_loop(self):
        while self.is_connected:
            try:
                if self.connection_mode.get() == "SERIAL" and self.ser:
                    line_bytes = self.ser.readline()
                    if line_bytes:
                        try:
                            line = line_bytes.decode('utf-8', errors='replace').strip()
                            if line:
                                self.root.after(0, lambda l=line: self.log_message(f"<<< {l}", 'rx'))
                        except Exception:
                            pass

                elif self.connection_mode.get() == "TCP" and self.sock:
                    try:
                        self.sock.settimeout(0.1) 
                        data = self.sock.recv(1024)
                        if not data: 
                            raise ConnectionResetError()
                        
                        text_chunk = data.decode('utf-8', errors='replace')
                        self.tcp_buffer += text_chunk
                        
                        while '\n' in self.tcp_buffer:
                            line, self.tcp_buffer = self.tcp_buffer.split('\n', 1)
                            clean_line = line.strip()
                            if clean_line:
                                self.root.after(0, lambda l=clean_line: self.log_message(f"<<< {l}", 'rx'))
                                
                    except socket.timeout:
                        continue
                    except Exception: 
                        raise

                else: time.sleep(0.1)
            except Exception:
                if self.is_connected:
                    self.root.after(0, self.disconnect)
                break

    def stop_auto_detect(self):
        """Użytkownik ręcznie przerywa autodetekcję."""
        self.auto_detect_stop = True

    def start_auto_detect(self):
        if self.is_connected:
            messagebox.showwarning("Błąd", "Najpierw rozłącz aktualne połączenie!")
            return

        if hasattr(self, 'auto_detect_running') and self.auto_detect_running:
            return

        mode = self.connection_mode.get()

        if mode == "SERIAL":
            selection = self.port_combobox.get()
            t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
            if not selection:
                messagebox.showwarning("Error", t['err_sel_port'])
                return
            target = selection.split(' - ')[0]
            self.log_message(f"{t['scan_start_com']}{target}...", 'sys')
        else:  # TCP
            t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
            ip = self.ip_var.get().strip()
            port_str = self.port_var.get().strip()
            if not ip or not port_str:
                messagebox.showwarning("Error", t['scan_err_ip'])
                return
            try:
                target = (ip, int(port_str))
            except ValueError:
                messagebox.showwarning("Error", t['scan_err_port'])
                return
            self.log_message(f"{t['scan_start_tcp']}{ip}:{port_str}...", 'sys')

        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
        self.btn_auto.config(state="disabled")
        self.btn_stop_auto.config(state="normal")
        self.btn_connect.config(state="disabled")
        self.lbl_auto_status.config(text=t['scan_status'])

        self.auto_detect_running = True
        self.auto_detect_stop = False
        self._auto_event = threading.Event()
        self._auto_user_yes = False
        threading.Thread(target=self.auto_detect_task,
                         args=(mode, target), daemon=True).start()

    def auto_detect_task(self, mode, target):
        parity_map = {'N': serial.PARITY_NONE, 'E': serial.PARITY_EVEN, 'O': serial.PARITY_ODD}

        def _finish_ui(status_text=""):
            self.root.after(0, lambda: self.btn_auto.config(text="🔍  Auto-Skan parametrów transmisji",
                                                            state="normal"))
            self.root.after(0, lambda: self.btn_stop_auto.config(state="disabled"))
            self.root.after(0, lambda: self.btn_connect.config(state="normal"))
            self.root.after(0, lambda t=status_text: self.lbl_auto_status.config(text=t))

        def _evaluate_and_ask(raw_data, label_info):
            """Wspólna ocena jakości danych i dialog z użytkownikiem.
            Zwraca True jeśli użytkownik zaakceptował, False w innym przypadku."""
            if not raw_data:
                return False
            valid_chars = sum(1 for b in raw_data
                              if (32 <= b <= 126) or b in (2, 3, 10, 13))
            total_chars = len(raw_data)
            if total_chars < 5 or (valid_chars / total_chars) <= 0.75:
                return False
            text = raw_data.decode('ascii', errors='ignore')
            if not re.search(r'[A-Za-z0-9]', text):
                return False

            clean_data = text.replace('\r', '<CR>').replace('\n', '<LF>')
            self.root.after(0, lambda cd=clean_data, li=label_info:
                self.log_message(f"Kandydat [{li}]  próbka: {cd}", 'rx'))

            self._auto_event.clear()
            self._auto_user_yes = False
            self.root.after(0, lambda li=label_info, cd=clean_data:
                self._show_confirm_dialog_ex(li, cd))
            self._auto_event.wait(timeout=120)
            return self._auto_user_yes

        # ================================================================
        # GAŁĄź SERIAL
        # ================================================================
        if mode == "SERIAL":
            port_name = target
            baud_rates = [9600, 1200, 2400, 4800, 19200, 38400, 57600, 115200]
            configs = [
                (8, 'N', 1), (7, 'E', 1), (7, 'O', 1), (8, 'E', 1), (8, 'N', 2),
            ]
            found_params = None
            found_data   = None

            for baud in baud_rates:
                if getattr(self, 'auto_detect_stop', False): break
                for bits, par, stop in configs:
                    if getattr(self, 'auto_detect_stop', False): break

                    label = f"{baud} {bits}{par}{stop}"
                    self.root.after(0, lambda lb=label:
                        self.log_message(f"Testuję: {lb}...", 'sys', save_to_file=False))
                    self.root.after(0, lambda lb=label:
                        self.lbl_auto_status.config(text=f"COM: {lb}"))

                    try:
                        ser = serial.Serial(
                            port=port_name, baudrate=baud,
                            bytesize=bits if bits == 8 else serial.SEVENBITS,
                            parity=parity_map[par],
                            stopbits=serial.STOPBITS_ONE if stop == 1 else serial.STOPBITS_TWO,
                            timeout=0.8
                        )
                        ser.reset_input_buffer()
                        try: ser.write(b'\r\nSI\r\n')
                        except Exception: pass
                        time.sleep(0.5)
                        raw_data = ser.read(200)
                        ser.close()
                    except Exception:
                        continue

                    if _evaluate_and_ask(raw_data, label):
                        found_params = (baud, bits, par, stop)
                        found_data = raw_data.decode('ascii', errors='ignore').replace('\r','<CR>').replace('\n','<LF>')
                        break
                    if getattr(self, 'auto_detect_stop', False): break
                else:
                    continue
                break

            if found_params and not getattr(self, 'auto_detect_stop', False):
                baud, bits, par, stop = found_params
                self.root.after(0, lambda b=baud, d=bits, p=par, s=stop, cd=found_data:
                    self._apply_confirmed_params('SERIAL', b, d, p, s, cd))
                _finish_ui(f"✓ {baud} {bits}{par}{stop}")
            elif getattr(self, 'auto_detect_stop', False):
                self.root.after(0, lambda: self.log_message(
                    "Auto-Skan COM przerwany przez użytkownika.", 'err'))
                _finish_ui("Przerwano")
            else:
                self.root.after(0, lambda: self.log_message(
                    "Wyczerpano kombinacje COM. Upewnij się, że waga nadaje ciągłe dane.", 'err'))
                _finish_ui("Brak wyniku")

        # ================================================================
        # GAŁĄź TCP
        # ================================================================
        else:
            ip, tcp_port = target
            self.root.after(0, lambda:
                self.lbl_auto_status.config(text=f"TCP: łączę z {ip}:{tcp_port}..."))
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(4.0)
                sock.connect((ip, tcp_port))
                sock.settimeout(2.0)
                self.root.after(0, lambda: self.log_message(
                    f"Auto-Skan TCP: połączono z {ip}:{tcp_port}", 'sys'))
                self.root.after(0, lambda:
                    self.lbl_auto_status.config(text=f"TCP: nasłuchuję..."))

                # Pobudzenie
                try: sock.sendall(b'\r\nSI\r\n')
                except Exception: pass
                time.sleep(0.5)

                raw_data = b""
                deadline = time.time() + 3.0
                while time.time() < deadline and not getattr(self, 'auto_detect_stop', False):
                    try:
                        chunk = sock.recv(512)
                        if not chunk: break
                        raw_data += chunk
                        if len(raw_data) >= 200: break
                    except socket.timeout:
                        break
                sock.close()

                label = f"{ip}:{tcp_port}"
                if _evaluate_and_ask(raw_data, label) and not getattr(self, 'auto_detect_stop', False):
                    clean = raw_data.decode('ascii', errors='ignore').replace('\r','<CR>').replace('\n','<LF>')
                    self.root.after(0, lambda cd=clean:
                        self._apply_confirmed_params('TCP', None, None, None, None, cd))
                    _finish_ui(f"✓ {ip}:{tcp_port}")
                elif getattr(self, 'auto_detect_stop', False):
                    self.root.after(0, lambda: self.log_message(
                        "Auto-Skan TCP przerwany przez użytkownika.", 'err'))
                    _finish_ui("Przerwano")
                else:
                    self.root.after(0, lambda: self.log_message(
                        "Auto-Skan TCP: dane nie wyglądają jak protokół wagowy. "
                        "Sprawdź adres IP i port.", 'err'))
                    _finish_ui("Brak wyniku")

            except Exception as e:
                self.root.after(0, lambda err=str(e): self.log_message(
                    f"Auto-Skan TCP: błąd połączenia – {err}", 'err'))
                _finish_ui("Błąd TCP")

        self.auto_detect_running = False

    # --- Niestandardowe okno dialogowe TAK / NIE / Zakończ ---
    def _show_confirm_dialog_ex(self, label_info, clean_data):
        t = TRANSLATIONS.get(self.current_lang, TRANSLATIONS['PL'])
        dlg = tk.Toplevel(self.root)
        dlg.title(t['candidate_found'])
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.transient(self.root)
        dlg.update_idletasks()
        rx, ry = self.root.winfo_x(), self.root.winfo_y()
        rw, rh = self.root.winfo_width(), self.root.winfo_height()
        dlg.geometry(f"+{rx + rw//2 - 250}+{ry + rh//2 - 130}")

        tk.Label(dlg, text=f"{t['candidate_found']}: [{label_info}]\n\nSample:\n{clean_data[:160]}\n",
                 justify="left", font=("Courier", 9), padx=10, pady=6).pack()
        tk.Label(dlg, text=t['confirm_scan'], font=("Arial", 10, "bold"), fg="#1a1a6e", padx=10, pady=4).pack()

        btn_frame = ttk.Frame(dlg)
        btn_frame.pack(pady=10)

        def on_yes():
            self._auto_user_yes = True
            dlg.destroy()
            self._auto_event.set()
        def on_no():
            self._auto_user_yes = False
            dlg.destroy()
            self._auto_event.set()
        def on_stop():
            self.auto_detect_stop = True
            self._auto_user_yes = False
            dlg.destroy()
            self._auto_event.set()

        ttk.Button(btn_frame, text=t['yes'], command=on_yes).pack(side="left", padx=8)
        ttk.Button(btn_frame, text=t['no'], command=on_no).pack(side="left", padx=8)
        ttk.Button(btn_frame, text=t['stop_btn'], command=on_stop).pack(side="left", padx=8)

    def _show_confirm_dialog(self, baud, bits, par, stop, clean_data):
        """Wsteczna kompatybilność (wywoływana ze starego kodu COM)."""
        parity_ui = {'N': "None", 'E': "Even", 'O': "Odd"}
        label = f"{baud} baud | {bits} data | {parity_ui.get(par,par)} | {stop} stop"

    def _apply_confirmed_params(self, mode, baud, bits, par, stop, clean_data):
        parity_ui = {'N': "None", 'E': "Even", 'O': "Odd"}
        if mode == 'SERIAL':
            self.log_message(f"Zaakceptowano parametry COM: {baud} {bits}{par}{stop}", 'sys')
            self.baud_combobox.set(baud)
            self.databits_combo.set(bits)
            self.parity_combo.set(parity_ui.get(par, "None"))
            self.stopbits_combo.set(str(stop))
            summary = (
                f"Parametry COM ustawione automatycznie:\n\n"
                f"  Baud rate : {baud}\n"
                f"  Data bits : {bits}\n"
                f"  Parity    : {parity_ui.get(par, par)}\n"
                f"  Stop bits : {stop}\n\n"
                f"Próbka danych: {clean_data[:120]}\n\n"
                f"Możesz teraz nacisnąć 'Połącz'."
            )
        else:  # TCP
            self.log_message(f"Auto-Skan TCP: połączenie OKi, dane wyglądają poprawnie.", 'sys')
            summary = (
                f"Połączenie TCP poprawne!\n\n"
                f"Adres IP : {self.ip_var.get()}\n"
                f"Port TCP : {self.port_var.get()}\n\n"
                f"Próbka danych: {clean_data[:120]}\n\n"
                f"Możesz teraz nacisnąć 'Połącz'."
            )
        messagebox.showinfo("Auto-Skan zakończony", summary)

    def on_close(self):
        self.save_config()
        self.disconnect()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SerialTerminalGUI(root)
    root.mainloop()