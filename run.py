

import sys
import traceback

try:
    # Импортируем основные библиотеки
    from PyQt5.QtWidgets import QApplication
    from main import main  # или simple_generator.py
    
    # Запускаем
    main()
    
except Exception as e:
    print("Произошла ошибка!")
    print(f"Тип ошибки: {type(e).__name__}")
    print(f"Сообщение: {e}")
    traceback.print_exc()
    input("Нажмите Enter для выхода...")