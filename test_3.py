import unittest
from unittest.mock import patch, mock_open
from lab3py_f import app

class TestLab3(unittest.TestCase):
    
    def setUp(self):
        # тестовый клиент для фласк приложения
        self.client = app.test_client()
        
        # заглушка для open (чтобы не создавался реальный файл)
        self.file_patch = patch('builtins.open', mock_open())
        self.mock_file = self.file_patch.start()
    
    def tearDown(self):
        # заглушки стоп
        self.file_patch.stop()
    
    def test_index_page_returns_form(self):
        """Проверяем, что главная страница возвращает HTML-форму"""
        response = self.client.get('/')
        
        # ответ должен быть 200 (успех)
        self.assertEqual(response.status_code, 200)
        
        # проверяем что в ответе есть хтмл с формой
        self.assertIn(b'<form', response.data)
        self.assertIn('Как вас зовут?', response.data.decode('utf-8'))
        self.assertIn('Сколько лет?', response.data.decode('utf-8'))
        self.assertIn('Отправить', response.data.decode('utf-8'))
    
    def test_submit_saves_data_to_file(self):
        """Проверяем, что при отправке формы данные сохраняются в файл"""
        
        # тестовые данные для отправки 
        test_data = {
            'name': 'Анна',
            'age': '20',
            'school': 'ОмГТУ',
            'mood': 'прекрасное'
        }
        
        # Отправляем POST-запрос с данными
        response = self.client.post('/submit', data=test_data)
        
        #проверяем успешность ответа
        self.assertEqual(response.status_code, 200)
        self.assertIn('Данные сохранены!', response.data.decode('utf-8'))
        
        # Проверяем что open был вызван для записи
        self.mock_file.assert_called_once_with('responses.txt', 'a', encoding='utf-8')
        
        # Получаем ручку файла и проверяем что записали правильные данные
        file_handle = self.mock_file()
        expected_write = "Имя: Анна | Возраст: 20 | Учебное заведение: ОмГТУ | Настроение: прекрасное\n"
        file_handle.write.assert_called_once_with(expected_write)
    
    def test_submit_with_different_mood(self):
        """Проверяем отправку с разными вариантами настроения"""
        
        test_cases = [
            ('хорошее', "Настроение: хорошее"),
            ('нормальное', "Настроение: нормальное"),
            ('плохое', "Настроение: плохое"),
        ]
        
        for mood, expected_text in test_cases:
            with self.subTest(mood=mood):
                # Сбрасываем заглушку перед каждым тестом
                self.mock_file.reset_mock()
                
                test_data = {
                    'name': 'Тест',
                    'age': '18',
                    'school': 'Школа',
                    'mood': mood
                }
                
                response = self.client.post('/submit', data=test_data)
                self.assertEqual(response.status_code, 200)
                
                # Проверяем что записалось с правильным настроением
                file_handle = self.mock_file()
                call_args = file_handle.write.call_args[0][0]
                self.assertIn(expected_text, call_args)

    def test_submit_invalid_age_negative_or_zero(self):
        """Проверяем обработку отрицательного или нулевого возраста"""
        invalid_ages = ['-1', '0', '-25']
        
        for age in invalid_ages:
            with self.subTest(age=age):
                self.mock_file.reset_mock()
                test_data = {
                    'name': 'Иван',
                    'age': age,
                    'school': 'МГУ',
                    'mood': 'хорошее'
                }
                response = self.client.post('/submit', data=test_data)
                
                # Валидация должна отклонить запрос: файл открываться не должен
                self.mock_file.assert_not_called()
                # В ответе не должно быть сообщения об успехе
                self.assertNotIn('Данные сохранены!', response.data.decode('utf-8'))

    def test_submit_invalid_text_fields(self):
        """Проверяем ввод чисел и спецсимволов в поля имени и учебного заведения"""
        invalid_cases = [
            {'name': '12345', 'school': 'Школа'},
            {'name': 'Ан@на', 'school': 'ОмГТУ'},
            {'name': '#!@', 'school': 'Лицей'},
            {'name': 'Иван', 'school': '123'},
            {'name': 'Анна', 'school': 'Универ$итет'},
            {'name': 'Test_99', 'school': 'Колледж'}
        ]
        
        for case in invalid_cases:
            with self.subTest(case=case):
                self.mock_file.reset_mock()
                test_data = {
                    'name': case['name'],
                    'age': '20',
                    'school': case['school'],
                    'mood': 'нормальное'
                }
                response = self.client.post('/submit', data=test_data)
                
                # Валидация должна отклонить запрос: файл открываться не должен
                self.mock_file.assert_not_called()
                # В ответе не должно быть сообщения об успехе
                self.assertNotIn('Данные сохранены!', response.data.decode('utf-8'))
                
# Запуск тестов
if __name__ == "__main__":
    unittest.main(verbosity=2)