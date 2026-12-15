import ast
import operator
import tkinter as tk
import customtkinter as ctk

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

_ALLOWED = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

def safe_calculate(expression):
    expression = expression.replace("×", "*").replace("÷", "/").replace("−", "-")
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Степень слишком большая")
            result = _ALLOWED[type(node.op)](left, right)
            if abs(result) > 1e100:
                raise ValueError("Слишком большое число")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED:
            return _ALLOWED[type(node.op)](visit(node.operand))
        raise ValueError("Недопустимое выражение")

    return visit(tree)

class Calculator(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Modern Calculator")
        self.geometry("390x650")
        self.minsize(340, 560)
        self.expression = ""
        self.history_items = []
        self.dark = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=20, pady=(18, 8))
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(top, text="CALCULATOR", font=ctk.CTkFont(size=13, weight="bold"),
                     text_color=("gray45", "gray65")).grid(row=0, column=0, sticky="w")
        self.theme_btn = ctk.CTkButton(top, text="🌙", width=42, height=36,
                                       corner_radius=12, command=self.toggle_theme)
        self.theme_btn.grid(row=0, column=1, padx=(8, 0))
        self.history_btn = ctk.CTkButton(top, text="История", width=82, height=36,
                                         corner_radius=12, command=self.show_history)
        self.history_btn.grid(row=0, column=2, padx=(8, 0))

        display = ctk.CTkFrame(self, corner_radius=22)
        display.grid(row=1, column=0, sticky="ew", padx=18, pady=10)
        display.grid_columnconfigure(0, weight=1)
        self.preview = ctk.CTkLabel(display, text="", anchor="e",
                                    font=ctk.CTkFont(size=17),
                                    text_color=("gray50", "gray55"))
        self.preview.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 2))
        self.screen = ctk.CTkLabel(display, text="0", anchor="e",
                                   font=ctk.CTkFont(size=38, weight="bold"))
        self.screen.grid(row=1, column=0, sticky="ew", padx=18, pady=(0, 18))

        keypad = ctk.CTkFrame(self, fg_color="transparent")
        keypad.grid(row=2, column=0, sticky="nsew", padx=18, pady=(8, 18))
        for col in range(4):
            keypad.grid_columnconfigure(col, weight=1, uniform="col")
        for row in range(5):
            keypad.grid_rowconfigure(row, weight=1, uniform="row")

        buttons = [
            ("AC", 0, 0, "utility"), ("⌫", 0, 1, "utility"), ("%", 0, 2, "utility"), ("÷", 0, 3, "operator"),
            ("7", 1, 0, "number"), ("8", 1, 1, "number"), ("9", 1, 2, "number"), ("×", 1, 3, "operator"),
            ("4", 2, 0, "number"), ("5", 2, 1, "number"), ("6", 2, 2, "number"), ("−", 2, 3, "operator"),
            ("1", 3, 0, "number"), ("2", 3, 1, "number"), ("3", 3, 2, "number"), ("+", 3, 3, "operator"),
            ("±", 4, 0, "utility"), ("0", 4, 1, "number"), (".", 4, 2, "number"), ("=", 4, 3, "equal"),
        ]
        for label, row, col, kind in buttons:
            colors = {
                "number": (("gray90", "gray20"), ("gray80", "gray28")),
                "utility": (("gray78", "gray32"), ("gray70", "gray40")),
                "operator": (("#DCEBFF", "#203B60"), ("#C7DFFF", "#294A75")),
                "equal": (("#2563EB", "#2563EB"), ("#1D4ED8", "#1D4ED8")),
            }
            fg, hover = colors[kind]
            text_color = "white" if kind == "equal" else ("gray12", "white")
            btn = ctk.CTkButton(
                keypad, text=label, height=58, corner_radius=17,
                font=ctk.CTkFont(size=21, weight="bold" if kind in ("operator", "equal") else "normal"),
                fg_color=fg, hover_color=hover, text_color=text_color,
                command=lambda value=label: self.press(value)
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

        self.bind("<Key>", self.on_key)
        self.bind("<Return>", lambda event: self.press("="))
        self.bind("<BackSpace>", lambda event: self.press("⌫"))
        self.bind("<Escape>", lambda event: self.press("AC"))

    def update_display(self):
        self.screen.configure(text=self.expression or "0")
        try:
            if self.expression:
                result = safe_calculate(self.expression)
                self.preview.configure(text=f"= {self.format_result(result)}")
            else:
                self.preview.configure(text="")
        except Exception:
            self.preview.configure(text="")

    @staticmethod
    def format_result(value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return f"{value:.10g}" if isinstance(value, float) else str(value)

    def press(self, value):
        if value == "AC":
            self.expression = ""
        elif value == "⌫":
            self.expression = self.expression[:-1]
        elif value == "=":
            if not self.expression:
                return
            try:
                result = safe_calculate(self.expression)
                formatted = self.format_result(result)
                self.history_items.insert(0, f"{self.expression} = {formatted}")
                self.history_items = self.history_items[:30]
                self.expression = formatted
            except ZeroDivisionError:
                self.preview.configure(text="На ноль делить нельзя")
                return
            except Exception:
                self.preview.configure(text="Проверь выражение")
                return
        elif value == "%":
            if self.expression:
                try:
                    self.expression = self.format_result(safe_calculate(self.expression) / 100)
                except Exception:
                    pass
        elif value == "±":
            if self.expression:
                self.expression = f"-({self.expression})"
        else:
            if value in "+−×÷" and not self.expression and value != "−":
                return
            self.expression += value
        self.update_display()

    def on_key(self, event):
        char = event.char
        if char and char in "0123456789.+-*/()%":
            mapped = {"*": "×", "/": "÷", "-": "−"}.get(char, char)
            self.press(mapped)

    def toggle_theme(self):
        self.dark = not self.dark
        ctk.set_appearance_mode("Dark" if self.dark else "Light")
        self.theme_btn.configure(text="☀️" if self.dark else "🌙")

    def show_history(self):
        window = ctk.CTkToplevel(self)
        window.title("История вычислений")
        window.geometry("340x430")
        window.transient(self)
        window.grid_columnconfigure(0, weight=1)
        window.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(window, text="История", font=ctk.CTkFont(size=22, weight="bold")
                     ).grid(row=0, column=0, padx=18, pady=(18, 10), sticky="w")
        frame = ctk.CTkScrollableFrame(window, corner_radius=14)
        frame.grid(row=1, column=0, sticky="nsew", padx=14, pady=8)
        if not self.history_items:
            ctk.CTkLabel(frame, text="Пока нет вычислений",
                         text_color=("gray45", "gray65")).pack(pady=25)
        else:
            for item in self.history_items:
                ctk.CTkLabel(frame, text=item, anchor="w",
                             font=ctk.CTkFont(size=14)).pack(fill="x", padx=8, pady=7)
        ctk.CTkButton(window, text="Очистить историю", fg_color="#DC4545",
                      hover_color="#B83232", command=lambda: self.clear_history(frame)
                      ).grid(row=2, column=0, padx=14, pady=(8, 16), sticky="ew")

    def clear_history(self, frame):
        self.history_items.clear()
        for widget in frame.winfo_children():
            widget.destroy()
        ctk.CTkLabel(frame, text="Пока нет вычислений",
                     text_color=("gray45", "gray65")).pack(pady=25)

if __name__ == "__main__":
    Calculator().mainloop()
