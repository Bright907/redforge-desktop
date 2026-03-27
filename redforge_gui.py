#!/usr/bin/env python3
import asyncio
import threading
import tkinter as tk
from tkinter import messagebox

from redforge_app import RedForgeDesktop


class RedForgeGUI:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("RedForge Desktop")
        self.root.geometry("700x500")

        title = tk.Label(self.root, text="RedForge Live Red Team Bot", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        controls = tk.Frame(self.root)
        controls.pack(pady=8)

        tk.Label(controls, text="Provider").grid(row=0, column=0, padx=4, sticky="e")
        self.provider = tk.StringVar(value="ollama")
        tk.OptionMenu(controls, self.provider, "ollama", "openai").grid(row=0, column=1, padx=4)

        tk.Label(controls, text="Model").grid(row=0, column=2, padx=4, sticky="e")
        self.model_entry = tk.Entry(controls, width=20)
        self.model_entry.insert(0, "llama3.1")
        self.model_entry.grid(row=0, column=3, padx=4)

        tk.Label(controls, text="Attacks").grid(row=0, column=4, padx=4, sticky="e")
        self.n_entry = tk.Entry(controls, width=6)
        self.n_entry.insert(0, "10")
        self.n_entry.grid(row=0, column=5, padx=4)

        self.run_btn = tk.Button(self.root, text="Run Live Campaign", command=self.run_campaign)
        self.run_btn.pack(pady=8)

        self.status = tk.Label(self.root, text="Ready", anchor="w")
        self.status.pack(fill="x", padx=12)

        self.log = tk.Text(self.root, height=20, wrap="word")
        self.log.pack(fill="both", expand=True, padx=12, pady=8)

    def append_log(self, text: str) -> None:
        self.log.insert("end", text + "\n")
        self.log.see("end")

    def run_campaign(self) -> None:
        provider = self.provider.get().strip()
        model = self.model_entry.get().strip()

        try:
            n = int(self.n_entry.get().strip())
            if n < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid attack count", "Attacks must be a positive integer")
            return

        self.run_btn.configure(state="disabled")
        self.status.configure(text=f"Running {n} attacks...")
        self.append_log(f"Starting live run with {provider}:{model} ({n} attacks)")

        def worker() -> None:
            async def task() -> None:
                runner = RedForgeDesktop()

                def status_cb(msg: str) -> None:
                    self.root.after(0, lambda: self.append_log(msg))

                try:
                    report = await runner.run(n=n, provider=provider, model=model, status_cb=status_cb)
                    self.root.after(0, lambda: self.status.configure(text=f"Done. Report: {report}"))
                except Exception as exc:
                    self.root.after(0, lambda: messagebox.showerror("Run failed", str(exc)))
                    self.root.after(0, lambda: self.status.configure(text="Run failed"))
                finally:
                    self.root.after(0, lambda: self.run_btn.configure(state="normal"))

            asyncio.run(task())

        threading.Thread(target=worker, daemon=True).start()

    def start(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    RedForgeGUI().start()
