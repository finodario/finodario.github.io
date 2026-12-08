#!/usr/bin/env python3
"""Enigma Desktop: dimostrazione storica. Non adatto a dati riservati."""
import hashlib
import hmac
import json
import os
import tempfile
from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

ABC = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
WIRING = ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "AJDKSIRUXBLHWTMCQGZNPYFVOE", "BDFHJLCPRTXVZNYEIWGAKMUSQO")
FORWARD = tuple(tuple(map(ABC.index, s)) for s in WIRING)
REVERSE = tuple(tuple(s.index(i) for i in range(26)) for s in FORWARD)
REFLECT = tuple(map(ABC.index, "YRUHQSLDPXNGOKMIEBFZCWVJAT"))
MAGIC = b"ENIGMA-DESKTOP 1\n"
LIMIT = 1024 * 1024

def settings(value):
    value = value.strip().upper()
    if len(value) != 3 or any(letter not in ABC for letter in value):
        raise ValueError("Inserisca tre lettere da A a Z per posizioni e anelli.")
    return [ABC.index(c) for c in value]

class Enigma:
    def __init__(self, position, rings):
        self.pos = settings(position)
        self.rings = settings(rings)
        # 26 precomputed mappings per rotor; index by position minus ring.
        self.fwd = tuple(tuple(tuple((row[(x+s)%26]-s)%26 for x in range(26)) for s in range(26)) for row in FORWARD)
        self.rev = tuple(tuple(tuple((row[(x+s)%26]-s)%26 for x in range(26)) for s in range(26)) for row in REVERSE)

    def step(self):
        l, m, r = self.pos
        if m == 4:      # II: E, double step
            l = (l + 1) % 26
        if m == 4 or r == 21:  # III: V
            m = (m + 1) % 26
        r = (r + 1) % 26
        self.pos = (l, m, r)
        return self.pos

    def letter(self, x):
        l,m,r = self.step()
        a,b,c = self.rings
        l,m,r = (l-a)%26,(m-b)%26,(r-c)%26
        f,g,h = self.fwd
        i,j,k = self.rev
        return k[r][j[m][i[l][REFLECT[f[l][g[m][h[r][x]]]]]]]

    def text(self, data):
        out = []
        for c in data:
            if "A" <= c <= "Z" or "a" <= c <= "z":
                x = ABC[self.letter(ord(c.upper())-65)]
                out.append(x if c.isupper() else x.lower())
            else:
                out.append(c)
        return "".join(out)

def encode(data, machine):
    tagged = hashlib.sha256(data).digest() + data
    out = bytearray()
    letter = machine.letter
    for value in tagged:
        out.append(65 + letter(value // 26))
        out.append(65 + letter(value % 26))
    return MAGIC + out

def decode(blob, machine):
    error = "Impostazioni diverse o file Enigma danneggiato."
    if not blob.startswith(MAGIC):
        raise ValueError("Questo non è un file creato da Enigma Desktop.")
    payload = blob[len(MAGIC):]
    if len(payload) < 64 or len(payload) % 2:
        raise ValueError(error)
    decoded = bytearray()
    letter = machine.letter
    for n in range(0,len(payload),2):
        a,b = payload[n]-65,payload[n+1]-65
        if not (0 <= a < 26 and 0 <= b < 26):
            raise ValueError(error)
        v = 26 * letter(a) + letter(b)
        if v > 255:
            raise ValueError(error)
        decoded.append(v)
    digest, data = decoded[:32], bytes(decoded[32:])
    if not hmac.compare_digest(digest, hashlib.sha256(data).digest()):
        raise ValueError(error)
    return data

def convert_file(source, destination, decrypt, pos, rings):
    machine = Enigma(pos, rings)
    cap = len(MAGIC) + 2*(LIMIT+32) if decrypt else LIMIT
    with open(source,"rb") as stream:
        raw = stream.read(cap+1)
    if len(raw) > cap:
        raise ValueError("Questa versione accetta originali fino a 1 MiB.")
    transformed = decode(raw,machine) if decrypt else encode(raw,machine)
    # Exclusive creation: never overwrite the selected input or an existing file.
    with open(destination,"xb") as stream:
        stream.write(transformed)

def preset_path():
    root = os.environ.get("LOCALAPPDATA") or Path.home() / ".config"
    return Path(root) / "EnigmaDesktop" / "presets.json"

def preset_value(position, rings):
    return ["".join(ABC[i] for i in settings(value)) for value in (position, rings)]

def read_presets(path):
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("Il file dei preset non è valido.")
    result = {}
    for name, pair in raw.items():
        if not name.strip() or len(name) > 48 or not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(s, str) for s in pair):
            raise ValueError("Il file dei preset non è valido.")
        result[name] = preset_value(*pair)
    return result

def write_presets(path, presets):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(presets, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def app(root, presets_file=None):
    root.title("Enigma Desktop | Laboratorio storico")
    root.geometry("720x640")
    root.minsize(580,550)
    frame = ttk.Frame(root,padding=18)
    frame.pack(fill="both",expand=True)
    ttk.Label(frame,text="Enigma Desktop",font=("Segoe UI",22,"bold")).pack(anchor="w")
    ttk.Label(frame,text="Enigma I · Rotori I–II–III · Riflettore B · Senza pannello a spine").pack(anchor="w",pady=(0,8))
    ttk.Label(frame,text="Uso didattico: non usare per dati riservati.",foreground="#a24914").pack(anchor="w",pady=(0,12))
    cfg = ttk.Frame(frame)
    cfg.pack(fill="x",pady=(0,12))
    pos, ring = tk.StringVar(value="AAA"),tk.StringVar(value="AAA")
    ttk.Label(cfg,text="Posizioni").pack(side="left",padx=(0,5))
    ttk.Entry(cfg,textvariable=pos,width=7).pack(side="left",padx=(0,20))
    ttk.Label(cfg,text="Anelli").pack(side="left",padx=(0,5))
    ttk.Entry(cfg,textvariable=ring,width=7).pack(side="left")
    path = presets_file if presets_file is not None else preset_path()
    preset_bar = ttk.Frame(frame)
    preset_bar.pack(fill="x", pady=(0,12))
    ttk.Label(preset_bar,text="Preset").pack(side="left",padx=(0,5))
    selection = ttk.Combobox(preset_bar,width=18,state="readonly")
    selection.pack(side="left",padx=(0,8))

    def refresh_presets():
        try:
            selection.configure(values=sorted(read_presets(path),key=str.casefold))
        except (ValueError,OSError) as exc:
            status.set("Preset non disponibili: " + str(exc))

    def save_preset():
        try:
            pair = preset_value(pos.get(),ring.get())
            name = simpledialog.askstring("Salva preset","Nome del preset (max 48 caratteri):",parent=root)
            if name is None:
                return
            name = name.strip()
            if not name or len(name) > 48:
                raise ValueError("Scelga un nome da 1 a 48 caratteri.")
            presets = read_presets(path)
            if name in presets and not messagebox.askyesno("Aggiorna preset",f"Sostituire il preset «{name}»?",parent=root):
                return
            presets[name] = pair
            write_presets(path,presets)
            refresh_presets()
            selection.set(name)
            status.set(f"Preset salvato: {name} ({pair[0]} / {pair[1]}).")
        except (ValueError,OSError) as exc:
            messagebox.showerror("Salva preset",str(exc),parent=root)

    def load_preset():
        name = selection.get()
        try:
            presets = read_presets(path)
            if name not in presets:
                status.set("Selezioni un preset. Se la lista è vuota, ne salvi uno.")
                refresh_presets()
                return
            position, rings = presets[name]
            pos.set(position)
            ring.set(rings)
            status.set(f"Preset caricato: {name} ({position} / {rings}).")
        except (ValueError,OSError) as exc:
            messagebox.showerror("Carica preset",str(exc),parent=root)

    selection.configure(postcommand=refresh_presets)
    save_btn = ttk.Button(preset_bar,text="Salva preset…",command=save_preset)
    save_btn.pack(side="left",padx=(0,6))
    load_btn = ttk.Button(preset_bar,text="Carica preset",command=load_preset)
    load_btn.pack(side="left")
    note = ttk.Notebook(frame)
    note.pack(fill="both",expand=True)
    texts, files = ttk.Frame(note,padding=12),ttk.Frame(note,padding=12)
    note.add(texts,text="Testo")
    note.add(files,text="File")
    ttk.Label(texts,text="Testo in ingresso").pack(anchor="w")
    inp = tk.Text(texts,height=5,wrap="word",undo=True)
    inp.pack(fill="both",expand=True,pady=(4,8))
    bar = ttk.Frame(texts)
    bar.pack(fill="x",pady=(0,8))
    status = tk.StringVar(value="Pronto. Tutta l’elaborazione resta sul PC.")
    ttk.Label(frame,textvariable=status,wraplength=550).pack(anchor="w",pady=(10,0))
    refresh_presets()
    ttk.Label(texts,text="Risultato").pack(anchor="w")
    out = tk.Text(texts,height=5,wrap="word",state="disabled")
    out.pack(fill="both",expand=True,pady=(4,0))

    def text_run():
        try:
            machine = Enigma(pos.get(),ring.get())
            value = inp.get("1.0","end-1c")
            if len(value) > 50000:
                raise ValueError("Limite del pannello Testo: 50.000 caratteri.")
            result = machine.text(value)
        except ValueError as exc:
            messagebox.showerror("Impostazioni",str(exc),parent=root)
            return
        out.configure(state="normal")
        out.delete("1.0","end")
        out.insert("1.0",result)
        out.configure(state="disabled")
        status.set("Posizioni finali: " + "".join(ABC[i] for i in machine.pos))

    def sample():
        pos.set("AAA")
        ring.set("AAA")
        inp.delete("1.0","end")
        inp.insert("1.0","AAAAA")
        text_run()

    def copy_output():
        value = out.get("1.0","end-1c")
        if value:
            root.clipboard_clear()
            root.clipboard_append(value)
            status.set("Risultato copiato.")

    ttk.Button(bar,text="Cifra / Decifra",command=text_run).pack(side="left")
    sample_btn = ttk.Button(bar,text="Prova AAAAA",command=sample)
    sample_btn.pack(side="left",padx=8)
    ttk.Button(bar,text="Copia risultato",command=copy_output).pack(side="left")
    ttk.Label(files,text="Esperimenti con file fino a 1 MiB",font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(0,8))
    ttk.Label(files,text="Scelga un file, poi dove salvare il risultato. L'originale non cambia. Per decifrare usi le stesse posizioni e gli stessi anelli usati per cifrare.",wraplength=480).pack(anchor="w",pady=(0,14))

    def file_run(decrypt):
        try:
            p, r = pos.get(), ring.get()
            settings(p)
            settings(r)
            source = filedialog.askopenfilename(parent=root,title="Scegli il file da trasformare",
                     filetypes=[("File Enigma","*.enigma"),("Tutti i file","*.*")] if decrypt else [("Tutti i file","*.*")])
            if not source:
                return
            name = Path(source).name
            if decrypt:
                original = name[:-7] if name.lower().endswith(".enigma") else name
                stem, suffix = Path(original).stem, Path(original).suffix
                suggested = (stem or "file") + ".recuperato" + suffix
            else:
                suggested = name + ".enigma"
            destination = filedialog.asksaveasfilename(parent=root,title="Salva con un nuovo nome",
                          initialdir=str(Path(source).parent),initialfile=suggested,
                          defaultextension="" if decrypt else ".enigma",confirmoverwrite=False)
            if not destination:
                return
            status.set("Elaborazione in corso…")
            root.update_idletasks()
            convert_file(source,destination,decrypt,p,r)
            status.set("Salvato: " + Path(destination).name)
        except FileExistsError:
            status.set("Nessun file sovrascritto.")
            messagebox.showerror("Nome già in uso","Scelga un nome per un file nuovo.",parent=root)
        except (ValueError,OSError) as exc:
            status.set("Operazione non completata.")
            messagebox.showerror("Enigma Desktop",str(exc),parent=root)
    ttk.Button(files,text="Cifra un file…",command=lambda:file_run(False)).pack(anchor="w",pady=(0,8))
    ttk.Button(files,text="Decifra un file…",command=lambda:file_run(True)).pack(anchor="w")
    return sample_btn,out,(pos,ring,selection,save_btn,load_btn)

def self_test():
    from tempfile import TemporaryDirectory
    assert Enigma("AAA","AAA").text("AAAAA") == "BDZGO"
    assert Enigma("AAA","AAA").text("BDZGO") == "AAAAA"
    m = Enigma("ADU","AAA")
    assert ["".join(ABC[i] for i in m.step()) for _ in range(4)] == ["ADV","AEW","BFX","BFY"]
    with TemporaryDirectory() as tmp:
        a,b,c = (Path(tmp)/name for name in ("original.bin","encoded.enigma","restored.bin"))
        sample = bytes(range(256))*16 + "Caffè e π".encode()
        a.write_bytes(sample)
        convert_file(a,b,False,"QWE","KLM")
        convert_file(b,c,True,"QWE","KLM")
        assert c.read_bytes() == a.read_bytes() == sample
        try:
            convert_file(b,c,True,"QWE","KLM")
        except FileExistsError:
            pass
        else:
            raise AssertionError("Overwrite")
        try:
            convert_file(b,Path(tmp)/"wrong",True,"AAA","KLM")
        except ValueError:
            pass
        else:
            raise AssertionError("Wrong positions accepted")
    from unittest.mock import patch
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/"presets.json"
        root = tk.Tk()
        root.withdraw()
        try:
            btn,out,(pos,ring,selection,save,load) = app(root,path)
            btn.invoke()
            assert out.get("1.0","end-1c") == "BDZGO"
            pos.set(" qwe ")
            ring.set("klm")
            with patch.object(simpledialog,"askstring",return_value="Dimostrazione"):
                save.invoke()
                pos.set("XXX")
                with patch.object(messagebox,"askyesno",return_value=False):
                    save.invoke()
            assert read_presets(path) == {"Dimostrazione":["QWE","KLM"]}
        finally:
            root.destroy()
        root = tk.Tk()
        root.withdraw()
        try:
            _,_,(pos,ring,selection,_,load) = app(root,path)
            assert "Dimostrazione" in selection.cget("values")
            selection.set("Dimostrazione")
            load.invoke()
            assert (pos.get(),ring.get()) == ("QWE","KLM")
            path.write_text("{",encoding="utf-8")
            with patch.object(messagebox,"showerror") as warning:
                load.invoke()
                warning.assert_called_once()
            assert (pos.get(),ring.get()) == ("QWE","KLM")
            with patch.object(simpledialog,"askstring",return_value="Altro"), patch.object(messagebox,"showerror") as warning:
                save = app(root,path)[2][3]
                save.invoke()
                warning.assert_called_once()
            assert path.read_text(encoding="utf-8") == "{"
        finally:
            root.destroy()
    print("PASS historical vector, double stepping, binary round trip, wrong key, no overwrite, Tk buttons, presets across restart, cancellation and damaged JSON")

if __name__ == "__main__":
    if "--test" in sys.argv:
        self_test()
    else:
        root = tk.Tk()
        app(root)
        root.mainloop()
