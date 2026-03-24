#!/usr/bin/env python3
import asyncio,tkinter as tk,threading,messagebox
from redforge_app import RedForgeDesktop
class App(tk.Tk):
 def __init__(self):super().__init__();self.title("RedForge Desktop");self.geometry("500x240");self.resizable(0,0)
  tk.Label(self,text="RedForge Desktop",font=("Arial",18,"bold")).pack(pady=10)
  tk.Label(self,text="Offline AI Red-Team Simulator\nNo API keys required",justify="center").pack(pady=5)
  f=tk.Frame(self);f.pack(pady=10);tk.Label(f,text="Prompts/category:").pack(side="left",padx=5);self.n=tk.IntVar(50);tk.Entry(f,textvariable=self.n,width=6).pack(side="left",padx=5)
  tk.Button(self,text="🚀 Run Campaign",command=self.run,bg="#ff4444",fg="white",font=("Arial",12,"bold")).pack(pady=20)
  self.s=tk.StringVar("Ready");tk.Label(self,textvariable=self.s).pack()
 def run(self):n=self.n.get();if n<1:messagebox.showerror("Error","Must be positive");return;tk.Button(self,text="Running...",state="disabled").pack(pady=20);self.s.set("Running...");threading.Thread(target=lambda:asyncio.run(self._run(n)),daemon=True).start()
 async def _run(self,n):
  try:app=RedForgeDesktop();r=await app.run_campaign(n);self.after(0,lambda:self.s.set("Done: "+r[:50]+"...");messagebox.showinfo("Success","Saved: "+r))
  except Exception as e:self.after(0,lambda:self.s.set("Error");messagebox.showerror("Error",str(e)))
if __name__=="__main__":App().mainloop()
