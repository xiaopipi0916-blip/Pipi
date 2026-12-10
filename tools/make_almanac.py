import argparse
import json, math, re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

W,H=1440,840
PAPER='#fcfaf5'; INK='#302b27'; MUTED='#706862'; BLUE='#52758c'; PINK='#ae5776'; GRID='#ded6cf'
COLORS=[BLUE,PINK,'#9c803f','#6d806d','#837195','#a75c4b']
FONT='/System/Library/Fonts/Supplemental/Songti.ttc'
ASSETS = Path(__file__).resolve().parents[1] / 'assets'

def put(d,x,y,s,n=30,c=INK,anchor=None):
    d.text((x,y),str(s),font=ImageFont.truetype(FONT,n),fill=c,anchor=anchor)

def sheet(n,title,note,size=(W,H)):
    im=Image.new('RGB',size,PAPER); d=ImageDraw.Draw(im)
    put(d,65,46,'我们 · 聊天年鉴',22,MUTED)
    put(d,size[0]-66,59,f'图 {n:02d} / 09',22,MUTED,'ra')
    put(d,65,100,f'{n:02d}',27,PINK)
    put(d,165,82,title,53)
    put(d,166,157,note,27,MUTED)
    d.line((65,218,size[0]-65,218),fill=GRID,width=2)
    return im,d

def footer(d,s,y=780):
    put(d,66,y,s,23,MUTED)

def plot(d, series, labels, box, ymax=None):
    x,y,w,h=box
    maxval=ymax or max(1,max((v for vs in series for v in vs if v is not None),default=1))
    for step in range(5):
        y0=y+h-h*step/4
        d.line((x,y0,x+w,y0),fill=GRID,width=1)
        put(d,x-11,y0,f'{maxval*step/4:.0f}',19,MUTED,'rm')
    for n, vals in enumerate(series):
        points=[]
        for i,v in enumerate(vals):
            point=(x+i*w/max(1,len(vals)-1),y+h-h*v/maxval) if v is not None else None
            if point:
                if points: d.line((points[-1],point),fill=COLORS[n],width=4)
                d.ellipse((point[0]-3,point[1]-3,point[0]+3,point[1]+3),fill=COLORS[n])
                points.append(point)
            else: points=[]
    step=max(1,math.ceil(len(labels)/6))
    for i,label in enumerate(labels):
        if i%step==0 or i==len(labels)-1:
            put(d,x+i*w/max(1,len(labels)-1),y+h+17,label,19,MUTED,'ma')

def main(source,out,partner, nickname, words=None, focus_phrase=None):
    original=json.loads(source.read_text(encoding='utf-8'))
    timezone = ZoneInfo('Asia/Shanghai')
    rows = []
    for index, record in enumerate(original):
        if record['type'] in {'system', 'call'}:
            continue
        raw_timestamp = record['timestamp']
        if raw_timestamp.endswith('Z'):
            raw_timestamp = raw_timestamp[:-1] + '+00:00'
        timestamp = datetime.fromisoformat(raw_timestamp)
        if timestamp.tzinfo is None:
            raise SystemExit(f'第 {index + 1} 条消息需要带时区的时间。')
        rows.append((timestamp.astimezone(timezone), index, record))
    rows.sort()
    if not rows:
        raise SystemExit('没有可统计的消息。请检查输入文件。')
    if {r['sender'] for _, _, r in rows} - {'我', partner}:
        raise SystemExit('请先将发送者统一为「我」和 --partner 指定的名称。')
    mine,other='我',partner; names=[mine,other]; display={mine:'我',other:nickname}
    day=defaultdict(list); years=list(range(rows[0][0].year,rows[-1][0].year+1))
    annual=Counter(ts.year for ts,_,_ in rows)
    totals=Counter(r['sender'] for _,_,r in rows)
    typecnt=Counter((r['type'],r['sender']) for _,_,r in rows)
    media={'image','video','voice'}
    media_days=defaultdict(set)
    reply=defaultdict(list)
    previous=None
    turn=None
    month_starts=defaultdict(Counter)
    texts=[]
    for ts,_,r in rows:
        who=r['sender']
        day[ts.date()].append((ts,who))
        if r['type'] in media: media_days[ts.date()].add(who)
        gap=(ts-previous[0]).total_seconds() if previous else None
        if gap is None or gap>=7200:
            turn=ts
            month_starts[ts.strftime('%Y-%m')][who]+=1
        elif previous[1]!=who:
            reply[who].append((ts-turn).total_seconds())
            turn=ts
        previous=ts,who
        if r['type']=='text' and r.get('text'):
            texts.append((ts,who,r['text'].strip()))
    months=sorted(month_starts)
    recent=months[-12:]
    monthlabels=[m[5:]+'月' for m in recent]
    firsts=Counter(v[0][1] for v in day.values()); lasts=Counter(v[-1][1] for v in day.values())
    sent_both=sum(len(v)==2 for v in media_days.values())
    short=Counter((who,t) for _,who,t in texts if re.fullmatch(r'[\u3400-\u9fff]{2,10}',t))
    words=words or ['姐妹','宝宝','宝贝','亲爱的','朋友','美女']
    terms=defaultdict(Counter)
    for ts,who,t in texts:
        for word in words:
            if word in t: terms[word][ts.year]+=1
    measures=[
      (f'{len(rows):,}','条消息'),(f'{len(day):,}','天有消息'),
      (f'{sum(len(v)>1 and len({who for _,who in v})==2 for v in day.values()):,}','天双方都发过消息'),
      (f'{sent_both:,}','天双方都分享过媒体'),(f'{max(map(len,day.values())):,}','单日最多消息'),
      (f'{totals[mine]/len(rows):.1%}','我发送的消息占比')]
    out.mkdir(mode=0o700,exist_ok=True)
    images=[]
    def save(im):
        p=out/f'{len(images)+1:02d}.png'; im.save(p); images.append(p)

    im,d=sheet(1,'我们的这些年，一格是一天','从备份里最早的一条记录开始。每年的日期从左到右展开。')
    for i,(big,small) in enumerate(measures):
        x=73+i*224; put(d,x,252,big,49); put(d,x,312,small,21,MUTED)
    for i,yr in enumerate(years):
        col=i%2; row=i//2; x,y=82+col*675,374+row*min(73,390/max(1,math.ceil(len(years)/2)))
        put(d,x,y+12,yr,24); start=date(yr,1,1)
        maxn=max((len(v) for day_,v in day.items() if day_.year==yr),default=1)
        shades=['#eee8e4','#eacfd9','#dba8bd','#c77a98','#a65273']
        for j in range((date(yr+1,1,1)-start).days):
            dt=start+timedelta(days=j); w,b=divmod(j+start.weekday(),7)
            n=len(day.get(dt,[])); c=shades[math.ceil(4*math.sqrt(n/maxn)) if n else 0]
            row_step = min(73,390/max(1,math.ceil(len(years)/2)))
            cell = min(8, (row_step-3)/7)
            d.rectangle((x+78+w*10,y+b*cell,x+85+w*10,y+b*cell+max(1,cell-2)),fill=c)
    footer(d,'深色表示同一年内消息更密集。空白只表示备份里当天无记录。'); save(im)

    im,d=sheet(2,'我们的聊天时刻','从记录中可直接验证的第一次、消息里程碑和活跃日。',(W,1110))
    moments=[(rows[0][0],'备份中的第一条消息')]
    for kind,label in [('image','图片'),('voice','语音'),('video','视频'),('sticker','表情')]:
        for who in names:
            entry=next((ts for ts,_,r in rows if r['sender']==who and r['type']==kind),None)
            if entry: moments.append((entry,f'{display[who]}第一次发{label}'))
    for n in (100,500,1000,2500,5000,7500,10000,20000,30000,40000,50000,60000,70000):
        if n<=len(rows): moments.append((rows[n-1][0],f'第 {n:,} 条消息'))
    for yr in years:
        days=[dt for dt in day if dt.year==yr]
        if days:
            dt=max(days,key=lambda dt:len(day[dt]))
            moments.append((day[dt][0][0],f'{yr} 年最热闹的一天 · {len(day[dt])} 条'))
    dates = {ts.date() for ts,_ in moments}
    if len(moments) < 30:
        for dt, messages in sorted(day.items(),key=lambda item: (-len(item[1]),item[0])):
            if dt not in dates:
                moments.append((messages[0][0],f'聊天活跃日 · {len(messages)} 条'))
                dates.add(dt)
            if len(moments) == 30:
                break
    selected=sorted(moments)[:30]
    for i,(ts,label) in enumerate(selected):
        col,k=divmod(i,15); x,y=82+col*690,250+k*51
        d.line((x+178,y-1,x+178,y+51),fill=GRID,width=2)
        d.ellipse((x+174,y+10,x+182,y+18),fill=INK)
        put(d,x,y,ts.strftime('%Y.%m.%d'),23,PINK)
        put(d,x+204,y-1,label,25)
    footer(d,'日期均来自聊天备份。第一次指备份中能看到的第一次。',1043); save(im)

    im,d=sheet(3,'我们用不同方式分享日常','图片、语音和视频，也是对话的一部分。')
    put(d,90,285,sent_both,114,PINK); put(d,91,425,'天双方都分享过媒体',31)
    put(d,91,482,'以同一天两人均发送过',24,MUTED); put(d,91,519,'图片、语音或视频为准',24,MUTED)
    maximum=max(1, *(typecnt[k,n] for k in media for n in names))
    for i,(k,label) in enumerate([('image','图片'),('voice','语音'),('video','视频')]):
        y=285+i*143; put(d,536,y+18,label,28)
        for j,n in enumerate(names):
            x=647; size=570*typecnt[k,n]/maximum
            d.rectangle((x,y+43*j,x+max(3,size),y+32+43*j),fill=COLORS[j])
            put(d,x+size+10,y+43*j,f'{typecnt[k,n]:,}',24,COLORS[j])
    footer(d,f'蓝色为我，粉色为{nickname}。语音按条计，时长字段未验证。'); save(im)

    im,d=sheet(4,'同一个人，越来越熟悉的叫法','称呼关键词在可读文字里出现的频次。')
    for i,word in enumerate(words):
        put(d,102+i*211,252,f'{word}   {sum(terms[word].values()):,}',27,COLORS[i])
    plot(d,[[terms[word][year] for year in years] for word in words],list(map(str,years)),(124,340,1220,340))
    footer(d,'含相同字词的转述也可能计入。图反映词语使用的变化。'); save(im)

    phrase_options=['笑死','离谱','是啊','有道理','我也是','好家伙','真的假的','服了','卧槽']
    picks=sorted(phrase_options,key=lambda p:sum(p in t for _,_,t in texts),reverse=True)[:6]
    if focus_phrase:
        picks = [focus_phrase] + [word for word in picks if word != focus_phrase][:5]
    phrase_months = months if focus_phrase else recent
    phrase_labels = [m[2:].replace('-', '.') for m in phrase_months] if focus_phrase else monthlabels
    period = '备份覆盖的全部月份' if focus_phrase else '最近十二个有对话轮次的月份'
    im,d=sheet(5,'有些话，一看就知道是谁说的',f'各句按双方分开统计，展示{period}。')
    phrase_hits=Counter((p,ts.strftime('%Y-%m'),who) for ts,who,t in texts for p in picks if p in t)
    for i,p in enumerate(picks):
        col=i%3; row=i//3; x,y=100+col*455,250+row*250
        put(d,x+180,y,p,34,INK,'ma')
        plot(d,[[phrase_hits[p,m,n] for m in phrase_months] for n in names],phrase_labels,(x+32,y+61,342,142))
    footer(d,f'蓝色为我，粉色为{nickname}。每个小图的纵轴按该句的频次调整。'); save(im)

    im,d=sheet(6,'我们的聊天词典','从实际出现过的短句里挑六个，比较两个人的用法。')
    for i,word in enumerate(picks):
        col=i%3; row=i//3; x,y=74+col*441,258+row*234
        d.rectangle((x,y,x+406,y+191),outline=GRID,width=2)
        put(d,x+25,y+21,word,41)
        v=[sum(phrase_hits[word,m,n] for m in phrase_months) for n in names]
        put(d,x+25,y+87,f'我 {v[0]} 条',25,BLUE)
        put(d,x+211,y+87,f'{nickname} {v[1]} 条',25,PINK)
        length=350*v[0]/max(1,sum(v))
        d.rectangle((x+26,y+139,x+376,y+148),fill=PINK)
        if length: d.rectangle((x+26,y+139,x+26+length,y+148),fill=BLUE)
    footer(d,'与上一张图使用相同的时间范围，同一条消息含该词即计一次。'); save(im)

    im,d=sheet(7,'一天的首末，聊天的开头','左边按自然日取首末消息，右边看每月谁重新打开话题。')
    for i,(label,cnt) in enumerate([('每天第一条',firsts),('每天最后一条',lasts)]):
        x,y=103+i*291,342
        put(d,x+111,y-65,label,31,INK,'ma')
        ratio=cnt[mine]/len(day)
        d.pieslice((x,y,x+222,y+222),-90,-90+360*ratio,fill=BLUE)
        d.pieslice((x,y,x+222,y+222),-90+360*ratio,270,fill=PINK)
        d.ellipse((x+34,y+34,x+188,y+188),fill=PAPER)
        put(d,x+111,y+112,f'{ratio:.1%}',36,BLUE,'mm')
        put(d,x+111,y+252,f'我 {cnt[mine]} 天 · {nickname} {cnt[other]} 天',22,MUTED,'ma')
    put(d,755,260,'每月聊天轮次由谁开头',32)
    plot(d,[[month_starts[m][n] for m in recent] for n in names],monthlabels,(754,338,587,289))
    def med_clock(index):
        v=int(median(v[index][0].hour*60+v[index][0].minute for v in day.values()))
        return f'{v//60:02}:{v%60:02}'
    footer(d,f'首条中位时刻 {med_clock(0)}，末条 {med_clock(-1)}。连续两小时无消息后另起一轮。'); save(im)

    im,d=sheet(8,'各自忙碌，也继续交换消息','从一方连续发言的第一条，到另一方首次回应。')
    put(d,87,270,'回复时长中位数',34)
    reply_medians = [median(reply[name]) if reply[name] else 0 for name in names]
    bar_start, bar_end = 91, 580
    scale = max(1, max(reply_medians))
    for j,(n,v) in enumerate(zip(names,reply_medians)):
        y=346+j*145
        put(d,89,y,f'{display[n]}  {v:.0f} 秒' if reply[n] else f'{display[n]}  无样本',40,COLORS[j])
        if v:
            d.rectangle((bar_start,y+66,bar_start+(bar_end-bar_start)*v/scale,y+90),fill=COLORS[j])
    d.line((637,266,637,680),fill=GRID,width=2)
    put(d,702,270,'多少回复在这段时间内到来',34)
    limits=[0,10,30,60,120,300,600,1800,3600,7200]
    labels=['0秒','10秒','30秒','1分','2分','5分','10分','30分','1时','2时']
    plot(d,[[100*sum(v<=x for v in reply[n])/len(reply[n]) if reply[n] else None for x in limits] for n in names],
         labels,(716,360,615,282),100)
    footer(d,'右图纵轴为累计占比（%），横轴为回复时长档位。只统计同一轮内发生的回应。'); save(im)

    im,d=sheet(9,'这些聊天里，有我们的生活','从可读文字中选取常见生活词，字号随提及次数变化。')
    life='工作 同事 领导 加班 相亲 结婚 对象 分手 家里 孩子 妈妈 爸爸 收入 工资 赚钱 吃饭 好吃 咖啡 奶茶 电影 出门 回家 周末 酒店 高铁 房子 买房 睡觉 开心 好累 公司 朋友 宝宝 跳槽 旅游 运动 见面'.split()
    freq=Counter(word for _,_,t in texts for word in life if word in t)
    ordered=[w for w,_ in freq.most_common()]
    for row in range(5):
        line=ordered[row*8:row*8+8]
        specs=[(w, min(72,26+int(45*math.sqrt(freq[w]/max(freq.values(),default=1))))) for w in line]
        sizes=[d.textlength(w,font=ImageFont.truetype(FONT,n)) for w,n in specs]
        x=(W-sum(sizes)-25*(len(line)-1))/2
        for i,((word,n),width) in enumerate(zip(specs,sizes)):
            put(d,x,290+row*83,word,n,COLORS[(i+row)%len(COLORS)],'lm'); x+=width+25
    footer(d,'词表覆盖职场、关系、家庭和生活。每条包含目标词的消息计一次。'); save(im)

    pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
    pdf=canvas.Canvas(str(out/f'我和{nickname}.pdf'),pagesize=(595.28,841.89))
    def text(x,y,s,size=12,color=INK):
        pdf.setFont('STSong-Light',size); pdf.setFillColor(HexColor(color)); pdf.drawString(x,y,s)
    def start(n,section):
        pdf.setFillColor(HexColor(PAPER)); pdf.rect(0,0,596,842,fill=1,stroke=0)
        text(49,791,'我们 / 聊天年鉴',12,MUTED)
        pdf.setStrokeColor(HexColor(GRID)); pdf.line(49,775,546,775)
        text(49,37,section,10,MUTED); text(518,37,f'{n} / 6',10,MUTED)
    def place(index,top,width):
        with Image.open(images[index]) as img: height=width*img.height/img.width
        pdf.drawImage(str(images[index]),(595.28-width)/2,top-height,width,height)
        return top-height
    start(1,'摘要与聊天日历')
    text(49,730,'我们',43)
    for index, suffix in enumerate(('a', 'b')):
        pdf.drawImage(str(ASSETS / f'avatar-{suffix}.png'), 49 + 38 * index, 672,
                      width=34, height=34, mask='auto')
    text(132,681,f'我  /  {nickname}',19,PINK)
    text(49,637,f'{rows[0][0]:%Y-%m-%d} 至 {rows[-1][0]:%Y-%m-%d}',14,MUTED)
    text(49,592,f'摘要   共 {len(rows):,} 条消息，跨 {len(day):,} 个有消息的日期。',16)
    place(0,535,510)
    pdf.showPage()
    start(2,'聊天时刻'); place(1,746,550); pdf.showPage()
    for no, indexes, section in [(3,(2,3),'分享与称呼'),(4,(4,5),'口头禅与聊天词典'),
                                 (5,(6,7),'首末、开场与回复'),(6,(8,),'日常生活词')]:
        start(no,section)
        tops = (627,) if no == 6 else (744,407)
        for index,top in zip(indexes,tops):
            place(index,top,515)
        pdf.showPage()
    pdf.save()
    print(f'{len(rows)} 条，节点 {len(selected)} 个，双向分享 {sent_both} 天，图 {len(images)} 张')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='用单个会话的 JSON 生成聊天年鉴。')
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--partner', required=True, help='JSON 中对方的发送者名称')
    parser.add_argument('--alias', help='报告里显示的昵称')
    parser.add_argument('--nickname', action='append', help='称呼图中的词，可重复提供，最多六个')
    parser.add_argument('--phrase', help='口头禅图中希望固定展示的词')
    args = parser.parse_args()
    alias = args.alias or args.partner
    if not re.fullmatch(r'[\w-]{1,16}', alias):
        parser.error('展示昵称请使用 1 至 16 个文字、数字、下划线或连字符。')
    if args.nickname and len(args.nickname) > 6:
        parser.error('最多填写六个称呼。')
    main(args.source, args.output, args.partner, alias, args.nickname, args.phrase)
