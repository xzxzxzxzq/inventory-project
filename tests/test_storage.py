"""Проверка операций учета."""

import unittest

from inventory.storage import InventoryError, Storage


class StorageTest(unittest.TestCase):
    """Тесты картотеки в памяти."""

    def setUp(self):
        self.storage = Storage()
        self.storage.add('PC-001', 'ноутбук', 'Модель А', 70000,
                         'Бухгалтерия', 'Сотрудник 1')

    def test_add_writes_history(self):
        self.assertEqual(len(self.storage.history('PC-001')), 1)

    def test_duplicate_number_is_rejected(self):
        with self.assertRaises(InventoryError):
            self.storage.add('PC-001', 'монитор', 'Модель Б', 100,
                             'Склад', 'Сотрудник 2')

    def test_move_changes_department(self):
        self.storage.move('PC-001', 'Отдел ИТ', 'Сотрудник 2')
        self.assertEqual(self.storage.get('PC-001')['department'],
                         'Отдел ИТ')

    def test_written_off_item_is_not_moved(self):
        self.storage.move('PC-001', 'Склад', 'Сотрудник 2', 'списано')
        with self.assertRaises(InventoryError):
            self.storage.move('PC-001', 'Отдел ИТ', 'Сотрудник 3')

    def test_totals_skip_written_off(self):
        self.storage.add('PC-002', 'монитор', 'Модель Б', 15000,
                         'Бухгалтерия', 'Сотрудник 1')
        self.storage.move('PC-001', 'Бухгалтерия', 'Сотрудник 1', 'списано')
        row = self.storage.totals()[0]
        self.assertEqual((row['amount'], row['cost']), (1, 15000))


if __name__ == '__main__':
    unittest.main()
