#!/usr/bin/env python3
import tkinter as tk,threading,asyncio
exec(open("redforge_app.py").read())
root = tk.Tk()
root.title("RedForge Desktop");root.geometry("400x200")
tk.Label(root,text="RedForge Desktop",font=("Arial",16,"bold")).pack(pady=20)
tk.Button(root,text="Run Campaign",command=lambda:threading.Thread(target=lambda:asyncio.run(RedForgeDesktop().run()),daemon=True).start()).pack(pady=20)
root.mainloop()
