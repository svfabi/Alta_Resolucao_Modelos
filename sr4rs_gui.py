import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import subprocess
import threading
import sys

# Tenta importar bibliotecas para visualização (opcionais para a GUI rodar, mas necessárias para ver imagens)
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import rasterio
    from rasterio.plot import show
    HAS_VISUALIZATION = True
except ImportError:
    HAS_VISUALIZATION = False

class SR4RSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SR4RS - Super Resolution for Remote Sensing Interface")
        self.root.geometry("900x700")
        
        # Configuração de Estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Variáveis de Caminho
        self.sr4rs_dir = tk.StringVar(value=os.path.join(os.getcwd(), "sr4rs")) # Assume pasta 'sr4rs' no diretório atual
        self.input_lr_path = tk.StringVar()
        self.model_path = tk.StringVar()
        self.output_hr_path = tk.StringVar()
        
        # Variáveis de Treinamento
        self.train_patches_dir = tk.StringVar()
        self.val_patches_dir = tk.StringVar()
        self.epochs = tk.IntVar(value=100)
        self.batch_size = tk.IntVar(value=16)
        self.save_model_dir = tk.StringVar()

        # Variáveis de Visualização
        self.vis_lr_path = tk.StringVar()
        self.vis_hr_path = tk.StringVar()

        self.create_menu()
        self.create_main_layout()
        
        # Verifica dependências visuais
        if not HAS_VISUALIZATION:
            self.log("AVISO: Bibliotecas 'matplotlib' e 'rasterio' não encontradas. A visualização de imagens será limitada.")

    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # Menu Arquivo
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Configurar Caminho SR4RS", command=self.config_sr4rs_path)
        file_menu.add_separator()
        file_menu.add_command(label="Sair", command=self.root.quit)
        menubar.add_cascade(label="Arquivo", menu=file_menu)
        
        # Menu Ajuda
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Sobre", command=lambda: messagebox.showinfo("Sobre", "Interface GUI para SR4RS.\nCertifique-se de ter o ambiente Python configurado com OTBTF."))
        menubar.add_cascade(label="Ajuda", menu=help_menu)
        
        self.root.config(menu=menubar)

    def create_main_layout(self):
        # Notebook (Abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        # Aba 1: Inferência (Executar Super-Resolução)
        self.frame_inference = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_inference, text="Executar Super-Resolução")
        self.setup_inference_tab()

        # Aba 2: Treinamento
        self.frame_train = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_train, text="Treinar Novo Modelo")
        self.setup_training_tab()

        # Aba 3: Visualização
        self.frame_vis = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_vis, text="Visualizar Resultados")
        self.setup_visualization_tab()

        # Área de Log (Console)
        log_frame = ttk.LabelFrame(self.root, text="Log de Execução")
        log_frame.pack(fill='both', padx=10, pady=5, side='bottom')
        
        self.log_text = tk.Text(log_frame, height=8, state='disabled', bg='#f0f0f0')
        self.log_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Barra de Progresso
        self.progress = ttk.Progressbar(self.root, orient='horizontal', mode='indeterminate')
        self.progress.pack(fill='x', padx=10, pady=2)

    def setup_inference_tab(self):
        frame = ttk.Frame(self.frame_inference, padding="20")
        frame.pack(fill='both', expand=True)

        # Grid Layout
        row = 0
        ttk.Label(frame, text="Configurações de Inferência", font=('Helvetica', 12, 'bold')).grid(row=row, column=0, columnspan=3, pady=10, sticky='w')
        
        # Entrada LR
        row += 1
        ttk.Label(frame, text="Imagem Sentinel-2 (LR):").grid(row=row, column=0, sticky='w', pady=5)
        ttk.Entry(frame, textvariable=self.input_lr_path, width=50).grid(row=row, column=1, padx=5)
        ttk.Button(frame, text="Selecionar", command=lambda: self.browse_file(self.input_lr_path, file_type="image")).grid(row=row, column=2)

        # Modelo
        row += 1
        ttk.Label(frame, text="Modelo Pré-treinado (SavedModel):").grid(row=row, column=0, sticky='w', pady=5)
        ttk.Entry(frame, textvariable=self.model_path, width=50).grid(row=row, column=1, padx=5)
        ttk.Button(frame, text="Selecionar Pasta", command=lambda: self.browse_file(self.model_path, file_type="folder")).grid(row=row, column=2)

        # Saída HR
        row += 1
        ttk.Label(frame, text="Salvar Imagem HR (.tif):").grid(row=row, column=0, sticky='w', pady=5)
        ttk.Entry(frame, textvariable=self.output_hr_path, width=50).grid(row=row, column=1, padx=5)
        ttk.Button(frame, text="Salvar Como", command=lambda: self.browse_file(self.output_hr_path, file_type="save")).grid(row=row, column=2)

        # Botão Executar
        row += 1
        ttk.Separator(frame, orient='horizontal').grid(row=row, column=0, columnspan=3, sticky='ew', pady=20)
        row += 1
        self.btn_run_inference = ttk.Button(frame, text="EXECUTAR SUPER-RESOLUÇÃO", command=self.run_inference)
        self.btn_run_inference.grid(row=row, column=0, columnspan=3, pady=10, ipady=5)

    def setup_training_tab(self):
        frame = ttk.Frame(self.frame_train, padding="20")
        frame.pack(fill='both', expand=True)

        row = 0
        ttk.Label(frame, text="Configurações de Treinamento", font=('Helvetica', 12, 'bold')).grid(row=row, column=0, columnspan=3, pady=10, sticky='w')

        # Patches Treino
        row += 1
        ttk.Label(frame, text="Pasta de Patches (Treino):").grid(row=row, column=0, sticky='w', pady=5)
        ttk.Entry(frame, textvariable=self.train_patches_dir, width=50).grid(row=row, column=1, padx=5)
        ttk.Button(frame, text="Selecionar Pasta", command=lambda: self.browse_file(self.train_patches_dir, file_type="folder")).grid(row=row, column=2)

        # Patches Validação
        row += 1
        ttk.Label(frame, text="Pasta de Patches (Validação):").grid(row=row, column=0, sticky='w', pady=5)
        ttk.Entry(frame, textvariable=self.val_patches_dir, width=50).grid(row=row, column=1, padx=5)
        ttk.Button(frame, text="Selecionar Pasta", command=lambda: self.browse_file(self.val_patches_dir, file_type="folder")).grid(row=row, column=2)

        # Parâmetros
        row += 1
        param_frame = ttk.Frame(frame)
        param_frame.grid(row=row, column=0, columnspan=3, sticky='w', pady=10)
        
        ttk.Label(param_frame, text="Épocas:").pack(side='left', padx=5)
        ttk.Entry(param_frame, textvariable=self.epochs, width=10).pack(side='left')
        
        ttk.Label(param_frame, text="Batch Size:").pack(side='left', padx=5)
        ttk.Entry(param_frame, textvariable=self.batch_size, width=10).pack(side='left')

        # Saída Modelo
        row += 1
        ttk.Label(frame, text="Pasta para Salvar Modelo:").grid(row=row, column=0, sticky='w', pady=5)
        ttk.Entry(frame, textvariable=self.save_model_dir, width=50).grid(row=row, column=1, padx=5)
        ttk.Button(frame, text="Selecionar Pasta", command=lambda: self.browse_file(self.save_model_dir, file_type="folder")).grid(row=row, column=2)

        # Botão Treinar
        row += 1
        ttk.Separator(frame, orient='horizontal').grid(row=row, column=0, columnspan=3, sticky='ew', pady=20)
        row += 1
        self.btn_train = ttk.Button(frame, text="INICIAR TREINAMENTO", command=self.run_training)
        self.btn_train.grid(row=row, column=0, columnspan=3, pady=10, ipady=5)

    def setup_visualization_tab(self):
        frame = ttk.Frame(self.frame_vis, padding="20")
        frame.pack(fill='both', expand=True)

        # Controles
        controls = ttk.Frame(frame)
        controls.pack(fill='x', pady=10)

        ttk.Label(controls, text="Original (LR):").pack(side='left', padx=5)
        ttk.Entry(controls, textvariable=self.vis_lr_path, width=30).pack(side='left')
        ttk.Button(controls, text="...", command=lambda: self.browse_file(self.vis_lr_path, file_type="image")).pack(side='left')

        ttk.Label(controls, text="Resultado (HR):").pack(side='left', padx=5)
        ttk.Entry(controls, textvariable=self.vis_hr_path, width=30).pack(side='left')
        ttk.Button(controls, text="...", command=lambda: self.browse_file(self.vis_hr_path, file_type="image")).pack(side='left')

        ttk.Button(controls, text="Visualizar Lado a Lado", command=self.visualize_comparison).pack(side='left', padx=20)

        # Área do Plot
        self.plot_frame = ttk.Frame(frame)
        self.plot_frame.pack(fill='both', expand=True)

    # --- Funções Auxiliares ---

    def log(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert('end', message + "\n")
        self.log_text.see('end')
        self.log_text.config(state='disabled')

    def browse_file(self, var, file_type="file"):
        if file_type == "folder":
            path = filedialog.askdirectory()
        elif file_type == "save":
            path = filedialog.asksaveasfilename(defaultextension=".tif", filetypes=[("GeoTIFF", "*.tif")])
        else:
            path = filedialog.askopenfilename(filetypes=[("Imagens", "*.tif *.tiff *.png *.jpg"), ("Todos", "*.*")])
        
        if path:
            var.set(path)

    def config_sr4rs_path(self):
        path = filedialog.askdirectory(title="Selecione a pasta raiz do repositório SR4RS")
        if path:
            self.sr4rs_dir.set(path)
            self.log(f"Caminho SR4RS atualizado: {path}")

    def check_sr4rs_script(self, script_name):
        script_path = os.path.join(self.sr4rs_dir.get(), script_name)
        if not os.path.exists(script_path):
            messagebox.showerror("Erro", f"Script não encontrado: {script_path}\nVerifique o caminho do SR4RS no menu Arquivo.")
            return None
        return script_path

    # --- Lógica de Execução ---

    def run_process(self, command, button_to_disable):
        def target():
            self.progress.start(10)
            button_to_disable.config(state='disabled')
            
            try:
                process = subprocess.Popen(
                    command, 
                    stdout=subprocess.PIPE, 
                    stderr=subprocess.PIPE, 
                    text=True,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                )
                
                while True:
                    output = process.stdout.readline()
                    if output == '' and process.poll() is not None:
                        break
                    if output:
                        self.root.after(0, self.log, output.strip())
                
                stderr = process.stderr.read()
                if stderr:
                    self.root.after(0, self.log, f"STDERR: {stderr}")

                if process.returncode == 0:
                    self.root.after(0, messagebox.showinfo, "Sucesso", "Processo concluído com sucesso!")
                else:
                    self.root.after(0, messagebox.showerror, "Erro", "O processo terminou com erros. Verifique o log.")

            except Exception as e:
                self.root.after(0, messagebox.showerror, "Erro Crítico", str(e))
            finally:
                self.root.after(0, self.progress.stop)
                self.root.after(0, lambda: button_to_disable.config(state='normal'))

        threading.Thread(target=target, daemon=True).start()

    def run_inference(self):
        script = self.check_sr4rs_script("sr.py")
        if not script: return

        input_img = self.input_lr_path.get()
        model = self.model_path.get()
        output_img = self.output_hr_path.get()

        if not all([input_img, model, output_img]):
            messagebox.showwarning("Aviso", "Preencha todos os campos de inferência.")
            return

        # Comando baseado na documentação do SR4RS
        # python sr.py --input input.tif --savedmodel model_dir --output output.tif
        cmd = [
            sys.executable, 
            script,
            "--input", input_img,
            "--savedmodel", model,
            "--output", output_img
        ]
        
        self.log(f"Iniciando inferência: {' '.join(cmd)}")
        self.run_process(cmd, self.btn_run_inference)

    def run_training(self):
        script = self.check_sr4rs_script("train.py")
        if not script: return

        train_dir = self.train_patches_dir.get()
        val_dir = self.val_patches_dir.get()
        save_dir = self.save_model_dir.get()

        if not all([train_dir, val_dir, save_dir]):
            messagebox.showwarning("Aviso", "Preencha todos os campos de treinamento.")
            return

        # Exemplo de comando de treino (ajustar conforme argumentos reais do sr4rs)
        cmd = [
            sys.executable,
            script,
            "--train_patches", train_dir,
            "--val_patches", val_dir,
            "--epochs", str(self.epochs.get()),
            "--batch_size", str(self.batch_size.get()),
            "--save_dir", save_dir
        ]

        self.log(f"Iniciando treinamento: {' '.join(cmd)}")
        self.run_process(cmd, self.btn_train)

    # --- Visualização ---

    def visualize_comparison(self):
        if not HAS_VISUALIZATION:
            messagebox.showerror("Erro", "Bibliotecas matplotlib/rasterio não instaladas.")
            return

        lr_path = self.vis_lr_path.get()
        hr_path = self.vis_hr_path.get()

        if not os.path.exists(lr_path) or not os.path.exists(hr_path):
            messagebox.showwarning("Aviso", "Arquivos de imagem não encontrados.")
            return

        # Limpa plot anterior
        for widget in self.plot_frame.winfo_children():
            widget.destroy()

        try:
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
            
            with rasterio.open(lr_path) as src_lr:
                show(src_lr, ax=ax1, title="Original (LR)")
            
            with rasterio.open(hr_path) as src_hr:
                show(src_hr, ax=ax2, title="Super-Resolução (HR)")

            canvas = FigureCanvasTkAgg(fig, master=self.plot_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill='both', expand=True)
            
        except Exception as e:
            messagebox.showerror("Erro na Visualização", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SR4RSApp(root)
    root.mainloop()