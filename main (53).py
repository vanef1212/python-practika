from tkinter import * 
from tkinter import ttk
import sqlite3
import hashlib

conn = sqlite3.connect('db.db')
cursor = conn.cursor()


try:
    with open('db.db.sql', 'r', encoding='utf-8') as f:
        sql_script = f.read()
        cursor.executescript(sql_script)
    conn.commit()
except FileNotFoundError:
    pass

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

class App:
    def __init__(self):
        self.root = Tk()
        self.root.title("Система управления товарами")
        self.root.geometry("1000x700")
        self.current_user = None
        self.show_login()
    
    def show_login(self):
        self.clear_window()
        
        frame = Frame(self.root)
        frame.pack(expand=True)
        
        Label(frame, text="Авторизация", font=("Arial", 16)).pack(pady=20)
        
        Label(frame, text="Логин:", font=("Arial", 12)).pack(pady=5)
        self.entry_user = Entry(frame, font=("Arial", 12))
        self.entry_user.pack(pady=5)
        
        Label(frame, text="Пароль:", font=("Arial", 12)).pack(pady=5)
        self.entry_pass = Entry(frame, font=("Arial", 12), show="*")
        self.entry_pass.pack(pady=5)
        
        Button(frame, text="Войти", font=("Arial", 12), command=self.login).pack(pady=10)
        Button(frame, text="Регистрация", font=("Arial", 12), command=self.show_register).pack(pady=5)
        
        self.label_result = Label(frame, text="", font=("Arial", 12), fg="red")
        self.label_result.pack(pady=10)
    
    def login(self):
        username = self.entry_user.get()
        password = self.entry_pass.get()
        
        cursor.execute("SELECT * FROM user_import WHERE field3=? AND field4=?", (username, password))
        result = cursor.fetchone()
        
        if result:
            self.current_user = {'role': result[0], 'name': result[1], 'login': result[2]}
            self.show_main_interface()
        else:
            self.label_result.config(text="Неверный логин или пароль")
    
    def show_register(self):
        self.clear_window()
        
        frame = Frame(self.root)
        frame.pack(expand=True)
        
        Label(frame, text="Регистрация", font=("Arial", 16)).pack(pady=20)
        
        Label(frame, text="ФИО:", font=("Arial", 12)).pack(pady=5)
        self.entry_name = Entry(frame, font=("Arial", 12), width=30)
        self.entry_name.pack(pady=5)
        
        Label(frame, text="Логин:", font=("Arial", 12)).pack(pady=5)
        self.entry_user = Entry(frame, font=("Arial", 12))
        self.entry_user.pack(pady=5)
        
        Label(frame, text="Пароль:", font=("Arial", 12)).pack(pady=5)
        self.entry_pass = Entry(frame, font=("Arial", 12), show="*")
        self.entry_pass.pack(pady=5)
        
        Button(frame, text="Зарегистрироваться", font=("Arial", 12), command=self.register).pack(pady=10)
        Button(frame, text="Назад к входу", font=("Arial", 12), command=self.show_login).pack(pady=5)
        
        self.label_result = Label(frame, text="", font=("Arial", 12), fg="green")
        self.label_result.pack(pady=10)
    
    def register(self):
        name = self.entry_name.get()
        username = self.entry_user.get()
        password = self.entry_pass.get()
        
        if name and username and password:
            cursor.execute("SELECT * FROM user_import WHERE field3=?", (username,))
            if cursor.fetchone():
                self.label_result.config(text="Пользователь уже существует", fg="red")
            else:
                cursor.execute("INSERT INTO user_import VALUES (?, ?, ?, ?)", 
                             ('Авторизированный клиент', name, username, password))
                conn.commit()
                self.label_result.config(text="Регистрация успешна!", fg="green")
        else:
            self.label_result.config(text="Заполните все поля", fg="red")
    
    def show_main_interface(self):
        self.clear_window()
        
        # Верхняя панель
        top_frame = Frame(self.root)
        top_frame.pack(fill=X, padx=10, pady=5)
        
        Label(top_frame, text=f"Пользователь: {self.current_user['name']} ({self.current_user['role']})", 
              font=("Arial", 12)).pack(side=LEFT)
        Button(top_frame, text="Выйти", command=self.show_login).pack(side=RIGHT)
        
        # Панель фильтров
        filter_frame = Frame(self.root)
        filter_frame.pack(fill=X, padx=10, pady=5)
        
        Label(filter_frame, text="Фильтр по названию:").pack(side=LEFT, padx=5)
        self.filter_name = Entry(filter_frame, width=20)
        self.filter_name.pack(side=LEFT, padx=5)
        
        Label(filter_frame, text="Цена от:").pack(side=LEFT, padx=5)
        self.filter_price_min = Entry(filter_frame, width=10)
        self.filter_price_min.pack(side=LEFT, padx=5)
        
        Label(filter_frame, text="до:").pack(side=LEFT, padx=5)
        self.filter_price_max = Entry(filter_frame, width=10)
        self.filter_price_max.pack(side=LEFT, padx=5)
        
        Button(filter_frame, text="Применить фильтр", command=self.apply_filter).pack(side=LEFT, padx=10)
        Button(filter_frame, text="Сбросить", command=self.reset_filter).pack(side=LEFT, padx=5)
        
        # Основной интерфейс
        main_frame = Frame(self.root)
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # Таблица товаров
        columns = ('Артикул', 'Наименование', 'Цена', 'Поставщик', 'Категория', 'Количество')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # Кнопки управления
        button_frame = Frame(self.root)
        button_frame.pack(fill=X, padx=10, pady=5)
        
        Button(button_frame, text="Обновить", command=self.load_products).pack(side=LEFT, padx=5)
        
        # Администратор - все права
        if self.current_user['role'] == 'Администратор':
            Button(button_frame, text="Добавить товар", command=self.add_product).pack(side=LEFT, padx=5)
            Button(button_frame, text="Редактировать", command=self.edit_product).pack(side=LEFT, padx=5)
            Button(button_frame, text="Удалить", command=self.delete_product).pack(side=LEFT, padx=5)
        
        # Менеджер - только добавление
        elif self.current_user['role'] == 'Менеджер':
            Button(button_frame, text="Добавить товар", command=self.add_product).pack(side=LEFT, padx=5)
        
        # Авторизированный клиент - только просмотр и фильтры
        
        self.load_products()
    
    def load_products(self, filtered_products=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if filtered_products is None:
            cursor.execute("SELECT field1, field2, field4, field5, field7, field9 FROM Tovar WHERE field1 IS NOT NULL AND field1 != 'Артикул'")
            products = cursor.fetchall()
        else:
            products = filtered_products
        
        for product in products:
            self.tree.insert('', 'end', values=product)
    
    def apply_filter(self):
        name_filter = self.filter_name.get().lower()
        price_min = self.filter_price_min.get()
        price_max = self.filter_price_max.get()
        
        cursor.execute("SELECT field1, field2, field4, field5, field7, field9 FROM Tovar WHERE field1 IS NOT NULL AND field1 != 'Артикул'")
        all_products = cursor.fetchall()
        
        filtered_products = []
        for product in all_products:
            # Фильтр по названию
            if name_filter and name_filter not in str(product[1]).lower():
                continue
            
            # Фильтр по цене
            try:
                price = float(product[2]) if product[2] else 0
                if price_min and price < float(price_min):
                    continue
                if price_max and price > float(price_max):
                    continue
            except (ValueError, TypeError):
                if price_min or price_max:
                    continue
            
            filtered_products.append(product)
        
        self.load_products(filtered_products)
    
    def reset_filter(self):
        self.filter_name.delete(0, END)
        self.filter_price_min.delete(0, END)
        self.filter_price_max.delete(0, END)
        self.load_products()
    
    def add_product(self):
        if self.current_user['role'] in ['Администратор', 'Менеджер']:
            self.product_window("Добавить товар")
    
    def edit_product(self):
        if self.current_user['role'] != 'Администратор':
            return
        
        selected = self.tree.selection()
        if not selected:
            return
        
        item = self.tree.item(selected[0])
        values = item['values']
        self.product_window("Редактировать товар", values)
    
    def delete_product(self):
        if self.current_user['role'] != 'Администратор':
            return
        
        selected = self.tree.selection()
        if not selected:
            return
        
        item = self.tree.item(selected[0])
        article = item['values'][0]
        product_name = item['values'][1]
        
        # Подтверждение удаления
        confirm_window = Toplevel(self.root)
        confirm_window.title("Подтверждение удаления")
        confirm_window.geometry("300x150")
        
        Label(confirm_window, text=f"Удалить товар:\n{product_name}?", font=("Arial", 12)).pack(pady=20)
        
        button_frame = Frame(confirm_window)
        button_frame.pack(pady=10)
        
        def confirm_delete():
            cursor.execute("DELETE FROM Tovar WHERE field1=?", (article,))
            conn.commit()
            self.load_products()
            confirm_window.destroy()
        
        Button(button_frame, text="Да", command=confirm_delete, bg="red", fg="white").pack(side=LEFT, padx=10)
        Button(button_frame, text="Отмена", command=confirm_window.destroy).pack(side=LEFT, padx=10)
    
    def product_window(self, title, values=None):
        window = Toplevel(self.root)
        window.title(title)
        window.geometry("400x400")
        
        labels = ['Артикул:', 'Наименование:', 'Единица измерения:', 'Цена:', 'Поставщик:', 'Производитель:', 'Категория:', 'Скидка:', 'Количество:', 'Описание:']
        entries = []
        
        for i, label in enumerate(labels):
            Label(window, text=label).grid(row=i, column=0, sticky=W, padx=10, pady=5)
            if i == 9:  # Описание - текстовое поле
                entry = Text(window, width=30, height=3)
            else:
                entry = Entry(window, width=30)
            entry.grid(row=i, column=1, padx=10, pady=5)
            entries.append(entry)
            
            if values and title == "Редактировать товар":
                # Получаем полные данные товара для редактирования
                cursor.execute("SELECT * FROM Tovar WHERE field1=?", (values[0],))
                full_data = cursor.fetchone()
                if full_data and i < len(full_data) and full_data[i]:
                    if i == 9:
                        entry.insert('1.0', str(full_data[i]))
                    else:
                        entry.insert(0, str(full_data[i]))
        
        def save_product():
            data = []
            for i, entry in enumerate(entries):
                if i == 9:  # Описание
                    data.append(entry.get('1.0', END).strip())
                else:
                    data.append(entry.get())
            
            if values and title == "Редактировать товар":  # Редактирование
                cursor.execute("UPDATE Tovar SET field2=?, field3=?, field4=?, field5=?, field6=?, field7=?, field8=?, field9=?, field10=? WHERE field1=?", 
                             (data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[8], data[9], data[0]))
            else:  # Добавление
                cursor.execute("INSERT INTO Tovar (field1, field2, field3, field4, field5, field6, field7, field8, field9, field10) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                             data)
            
            conn.commit()
            self.load_products()
            window.destroy()
        
        Button(window, text="Сохранить", command=save_product).grid(row=len(labels), column=0, columnspan=2, pady=20)
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", lambda: (conn.close(), self.root.destroy()))
        self.root.mainloop()

if __name__ == "__main__":
    app = App()
    app.run()

