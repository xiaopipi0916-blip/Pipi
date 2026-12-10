"""Convert one chat export to the local viewer's JSON format."""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


TYPES = {
    'text': 'text', '文字': 'text', '文本': 'text',
    'image': 'image', '图片': 'image', '照片': 'image',
    'voice': 'voice', 'audio': 'voice', '语音': 'voice',
    'video': 'video', '视频': 'video',
    'sticker': 'sticker', '表情': 'sticker', '表情包': 'sticker',
    'link': 'link', '链接': 'link', '分享': 'link',
    'call': 'call', '通话': 'call',
    'system': 'system', '系统': 'system',
}


def convert(args):
    timezone = ZoneInfo(args.timezone)
    messages = []
    skipped = 0
    with args.source.open(encoding=args.encoding, newline='') as file:
        reader = csv.DictReader(file)
        required = [args.time_col, args.sender_col, args.text_col, args.type_col]
        missing = [name for name in required if name and name not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f'找不到列 {missing}。实际表头是 {reader.fieldnames}')
        for row in reader:
            if not any(row.values()):
                continue
            sender = (row[args.sender_col] or '').strip()
            raw_type = (row[args.type_col] or '').strip().lower() if args.type_col else ''
            if TYPES.get(raw_type) == 'system':
                skipped += 1
                continue
            if sender not in {args.me, args.partner}:
                raise ValueError(f'第 {reader.line_num} 行发送者无法归属。请确认文件只有这段双人会话。')
            raw_time = (row[args.time_col] or '').strip()
            try:
                timestamp = datetime.strptime(raw_time, args.time_format) if args.time_format else (
                    datetime.fromisoformat(raw_time[:-1] + '+00:00' if raw_time.endswith('Z') else raw_time)
                )
            except ValueError as error:
                raise ValueError(f'第 {reader.line_num} 行时间格式无法识别，请设置 --time-format。') from error
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone)
            messages.append({
                'timestamp': timestamp.astimezone(timezone).isoformat(),
                'sender': '我' if sender == args.me else args.partner,
                'type': TYPES.get(raw_type, 'other' if raw_type else 'text'),
                'text': row[args.text_col] or '',
            })
    if not messages:
        raise ValueError('没有可导入的消息。')
    messages.sort(key=lambda item: item['timestamp'])
    with args.output.open('x', encoding='utf-8') as file:
        json.dump(messages, file, ensure_ascii=False, indent=2)
        file.write('\n')
    print(f'已写入 {len(messages):,} 条消息，跳过 {skipped:,} 条系统消息。')
    print(f"日期范围 {messages[0]['timestamp'][:10]} 至 {messages[-1]['timestamp'][:10]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--time-col', default='timestamp')
    parser.add_argument('--sender-col', default='sender')
    parser.add_argument('--text-col', default='text')
    parser.add_argument('--type-col', help='消息类型列，可省略')
    parser.add_argument('--time-format', help='例如 %%Y/%%m/%%d %%H:%%M:%%S')
    parser.add_argument('--timezone', default='Asia/Shanghai')
    parser.add_argument('--encoding', default='utf-8-sig')
    parser.add_argument('--me', required=True)
    parser.add_argument('--partner', required=True)
    args = parser.parse_args()
    if args.me.strip() == args.partner.strip() or args.partner.strip() == '我':
        parser.error('两位发送者需要不同的名称。对方的名称不能写成「我」。')
    try:
        convert(args)
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
