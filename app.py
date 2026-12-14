import ast
import operator
import customtkinter as ctk

# Безопасное вычисление: разрешены только числа и базовые операции.
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def safe_eval(expression):
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            left, right = visit(node.left), visit(node.right)
            return OPS[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.operand))
        raise ValueError("Недопустимое выражение")

    return visit(tree)


class Calculator(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Calculator")
        self.geometry("390x590")
        self.minsize(350, 540)
        self.configure(fg_color="#f5f6f8")

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.expression = ""
        self.just_calculated = False

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=26, pady=(24, 10))

        ctk.CTkLabel(
            header, text="Calculator",
            font=ctk.CTkFont(family="Segoe UI", size=21, weight="bold"),
            text_color="#20242b"
        ).pack(side="left")

        ctk.CTkLabel(
            header, text="STANDARD",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color="#8b929e"
        ).pack(side="right", pady=(5, 0))

        display = ctk.CTkFrame(
            self, fg_color="#ffffff", corner_radius=18,
            border_width=1, border_color="#e7e9ee"
        )
        display.grid(row=1, column=0, sticky="ew", padx=22, pady=(8, 18))

        self.expression_label = ctk.CTkLabel(
            display, text="",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            text_color="#89919d", anchor="e"
        )
        self.expression_label.pack(fill="x", padx=20, pady=(16, 0))

        self.result_label = ctk.CTkLabel(
            display, text="0",
            font=ctk.CTkFont(family="Segoe UI", size=38, weight="bold"),
            text_color="#20242b", anchor="e"
        )
        self.result_label.pack(fill="x", padx=20, pady=(0, 18))

        keypad = ctk.CTkFrame(self, fg_color="transparent")
        keypad.grid(row=2, column=0, sticky="nsew", padx=18, pady=(0, 20))

        for col in range(4):
            keypad.grid_columnconfigure(col, weight=1, uniform="keys")
        for row in range(5):
            keypad.grid_rowconfigure(row, weight=1, uniform="keys")

        keys = [
            ["AC", "⌫", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "−"],
            ["1", "2", "3", "+"],
            ["±", "0", ".", "="],
        ]

        for r, row in enumerate(keys):
            for c, key in enumerate(row):
                self.add_key(keypad, key, r, c)

        self.bind("<Key>", self.on_key)
        self.bind("<Escape>", lambda _event: self.clear())

    def add_key(self, parent, key, row, col):
        special = key in {"AC", "⌫", "%"}
        operator_key = key in {"÷", "×", "−", "+"}
        equals = key == "="

        if equals:
            fg, hover, text_color = "#2563eb", "#1d4ed8", "#ffffff"
        elif operator_key:
            fg, hover, text_color = "#e8efff", "#dce7ff", "#2456b8"
        elif special:
            fg, hover, text_color = "#e9ebef", "#dfe2e8", "#424956"
        else:
            fg, hover, text_color = "#ffffff", "#edf0f4", "#20242b"

        button = ctk.CTkButton(
            parent,
            text=key,
            command=lambda value=key: self.press(value),
            corner_radius=14,
            height=66,
            fg_color=fg,
            hover_color=hover,
            text_color=text_color,
            font=ctk.CTkFont(family="Segoe UI", size=19, weight="bold" if equals else "normal"),
            border_width=1 if not equals else 0,
            border_color="#e7e9ee"
        )
        button.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

    def update_display(self, preview=None):
        pretty = self.expression.replace("*", "×").replace("/", "÷").replace("-", "−")
        self.expression_label.configure(text=pretty)
        if preview is not None:
            self.result_label.configure(text=preview)
        elif not self.expression:
            self.result_label.configure(text="0")
        else:
            self.result_label.configure(text="")

    def clear(self):
        self.expression = ""
        self.just_calculated = False
        self.update_display("0")

    def press(self, key):
        if key == "AC":
            self.clear()
            return

        if key == "⌫":
            self.expression = self.expression[:-1]
            self.just_calculated = False
            self.update_display()
            return

        if key == "=":
            self.calculate()
            return

        if key == "±":
            if self.expression:
                self.expression = f"-({self.expression})"
                self.update_display()
            return

        if key == "%":
            try:
                value = safe_eval(self.expression) / 100
                self.expression = self.format_number(value)
                self.just_calculated = True
                self.update_display(self.expression)
            except Exception:
                self.update_display("Error")
            return

        value = {"÷": "/", "×": "*", "−": "-"}.get(key, key)
        if self.just_calculated and value not in {"+", "-", "*", "/"}:
            self.expression = ""
        self.just_calculated = False

        if value == ".":
            current_number = self.expression
            for op in "+-*/":
                current_number = current_number.split(op)[-1]
            if "." in current_number:
                return

        self.expression += value
        self.update_display()

    @staticmethod
    def format_number(value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return f"{value:.10g}" if isinstance(value, float) else str(value)

    def calculate(self):
        if not self.expression:
            return
        try:
            result = safe_eval(self.expression)
            self.expression_label.configure(
                text=self.expression.replace("*", "×").replace("/", "÷").replace("-", "−") + " ="
            )
            self.expression = self.format_number(result)
            self.result_label.configure(text=self.expression)
            self.just_calculated = True
        except ZeroDivisionError:
            self.result_label.configure(text="Cannot divide by zero")
            self.just_calculated = True
        except Exception:
            self.result_label.configure(text="Error")
            self.just_calculated = True

    def on_key(self, event):
        char = event.char
        if char in "0123456789." and char:
            self.press(char)
        elif char in "+-*/" and char:
            self.press({"*": "×", "/": "÷", "-": "−"}.get(char, char))
        elif event.keysym in ("Return", "KP_Enter"):
            self.calculate()
        elif event.keysym == "BackSpace":
            self.press("⌫")


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()
