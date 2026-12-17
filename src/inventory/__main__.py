"""Командная строка программы учета."""

import argparse

from .storage import STATUSES, InventoryError, Storage


def build_parser():
    """Описать команды программы."""
    parser = argparse.ArgumentParser(prog='inventory')
    parser.add_argument('--db', default='inventory.db', help='файл базы')
    commands = parser.add_subparsers(dest='command', required=True)
    add = commands.add_parser('add', help='поставить на учет')
    for name in ('inv_number', 'kind', 'model'):
        add.add_argument(name)
    add.add_argument('price', type=float)
    move = commands.add_parser('move', help='переместить')
    move.add_argument('inv_number')
    move.add_argument('--status', choices=STATUSES, default=STATUSES[0])
    for command in (add, move):
        command.add_argument('department')
        command.add_argument('employee')
    commands.add_parser('list', help='показать картотеку')
    commands.add_parser('report', help='итоги по подразделениям')
    return parser


def run(args, storage):
    """Выполнить команду и вернуть строки для вывода."""
    if args.command == 'add':
        storage.add(args.inv_number, args.kind, args.model, args.price,
                    args.department, args.employee)
        return [f'{args.inv_number}: поставлено на учет']
    if args.command == 'move':
        storage.move(args.inv_number, args.department, args.employee,
                     args.status)
        return [f'{args.inv_number}: {args.status}, {args.department}']
    if args.command == 'list':
        return [f"{row['inv_number']:8} {row['kind']:10} {row['model']:22} "
                f"{row['department']:14} {row['status']}"
                for row in storage.items()]
    return [f"{row['department']:14} {row['amount']:3} шт. "
            f"{row['cost']:12.2f} руб." for row in storage.totals()]


def main():
    """Разобрать аргументы и выполнить команду."""
    args = build_parser().parse_args()
    try:
        print('\n'.join(run(args, Storage(args.db))))
    except InventoryError as error:
        print(f'Ошибка: {error}')


if __name__ == '__main__':
    main()
