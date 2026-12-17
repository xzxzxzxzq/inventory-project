"""Хранение сведений о технике в базе данных SQLite."""

import sqlite3
from datetime import date

STATUSES = ('в эксплуатации', 'на складе', 'в ремонте', 'списано')

SCHEMA = """
CREATE TABLE IF NOT EXISTS equipment (
    inv_number TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    model TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    department TEXT NOT NULL,
    employee TEXT NOT NULL,
    status TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS movement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inv_number TEXT NOT NULL REFERENCES equipment (inv_number),
    moved_on TEXT NOT NULL,
    department TEXT NOT NULL,
    employee TEXT NOT NULL,
    status TEXT NOT NULL
);
"""


class InventoryError(Exception):
    """Ошибка учета: неверные данные или неизвестный номер."""


class Storage:
    """Операции с картотекой компьютерной техники."""

    def __init__(self, path=':memory:'):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def add(self, inv_number, kind, model, price, department, employee):
        """Поставить устройство на учет."""
        try:
            with self.db:
                self.db.execute(
                    'INSERT INTO equipment VALUES (?, ?, ?, ?, ?, ?, ?)',
                    (inv_number, kind, model, price, department, employee,
                     STATUSES[0]),
                )
                self._log(inv_number, department, employee, STATUSES[0])
        except sqlite3.IntegrityError as error:
            raise InventoryError(
                f'номер {inv_number} уже занят или цена отрицательна'
            ) from error

    def move(self, inv_number, department, employee, status=STATUSES[0]):
        """Передать устройство другому сотруднику или сменить статус."""
        if status not in STATUSES:
            raise InventoryError(f'неизвестный статус: {status}')
        if self.get(inv_number)['status'] == 'списано':
            raise InventoryError('списанное устройство нельзя переместить')
        with self.db:
            self.db.execute(
                'UPDATE equipment SET department = ?, employee = ?, '
                'status = ? WHERE inv_number = ?',
                (department, employee, status, inv_number),
            )
            self._log(inv_number, department, employee, status)

    def get(self, inv_number):
        """Вернуть карточку устройства."""
        row = self.db.execute(
            'SELECT * FROM equipment WHERE inv_number = ?', (inv_number,)
        ).fetchone()
        if row is None:
            raise InventoryError(f'номер {inv_number} не найден')
        return row

    def items(self):
        """Вернуть все карточки по порядку номеров."""
        return self.db.execute(
            'SELECT * FROM equipment ORDER BY inv_number').fetchall()

    def history(self, inv_number):
        """Вернуть историю перемещений устройства."""
        return self.db.execute(
            'SELECT * FROM movement WHERE inv_number = ? ORDER BY id',
            (inv_number,),
        ).fetchall()

    def totals(self):
        """Вернуть количество и стоимость техники по подразделениям."""
        return self.db.execute(
            'SELECT department, COUNT(*) AS amount, SUM(price) AS cost '
            "FROM equipment WHERE status <> 'списано' "
            'GROUP BY department ORDER BY department').fetchall()

    def _log(self, inv_number, department, employee, status):
        self.db.execute(
            'INSERT INTO movement '
            '(inv_number, moved_on, department, employee, status) '
            'VALUES (?, ?, ?, ?, ?)',
            (inv_number, date.today().isoformat(), department, employee,
             status),
        )
