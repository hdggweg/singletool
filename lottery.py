"""Local random draws with unique entries and optional exclusion across rounds."""
import csv
import io
import re
import secrets
from bisect import bisect_right


def parse_names(text):
    names=[]
    seen=set()
    nonempty=0
    for line in text.splitlines():
        name=line.strip()
        if not name:continue
        nonempty+=1
        if name not in seen:
            seen.add(name);names.append(name)
    return names,nonempty-len(names)


def parse_import_names(text,is_csv=False):
    if not is_csv:
        return parse_names(text)[0]
    names=[]
    reader=csv.reader(io.StringIO(text))
    for row in reader:
        if not row:continue
        cell=row[0].strip()
        if cell:names.append(cell)
    return parse_names('\n'.join(names))[0]


def parse_wheel_text(text,default_weight=10.0):
    items=[]
    for raw in text.splitlines():
        line=raw.strip()
        if not line:continue
        match=re.match(r'^(.+?)[\s,，:：\t]+([0-9]+(?:\.[0-9]+)?)$',line)
        if match:
            name=match.group(1).strip()
            weight=match.group(2)
        else:
            name=line
            weight=str(default_weight)
        if name:
            items.append((name,weight))
    return items


def format_draw_number(value,end=0,pad_zero=False):
    if not pad_zero:
        return str(value)
    width=max(1,len(str(end)))
    return str(value).zfill(width)


class Lottery:
    def __init__(self):
        self.drawn=set()
        self.winners=[]
        self.rounds=0
        self.random=secrets.SystemRandom()

    def eligible(self,names,exclude=True):
        return [name for name in names if not exclude or name not in self.drawn]

    def draw(self,text,count,exclude=True):
        return self.commit(self.pick(text,count,exclude))

    def pick(self,text,count,exclude=True):
        names,_=parse_names(text)
        if not names:raise ValueError('请先输入名单，每行一位。')
        if isinstance(count,bool) or not isinstance(count,int) or count<1:
            raise ValueError('中奖人数必须是大于 0 的整数。')
        pool=self.eligible(names,exclude)
        if count>len(pool):
            raise ValueError(f'当前可抽取 {len(pool)} 人，中奖人数不能超过此数量。')
        return self.random.sample(pool,count)

    def commit(self,winners):
        winners=list(winners)
        self.winners=winners
        self.drawn.update(winners)
        self.rounds+=1
        return list(winners)

    def reset(self):
        self.drawn.clear();self.winners=[];self.rounds=0


class NumberLottery(Lottery):
    @staticmethod
    def validate_range(start,end):
        if any(isinstance(value,bool) or not isinstance(value,int) for value in (start,end)):
            raise ValueError('起始号和结束号必须是整数。')
        if not 0<=start<=end<=999_999_999_999:
            raise ValueError('号码须在 0–999999999999 之间，起始号不能大于结束号。')

    def blocked(self,start,end,exclude=True):
        self.validate_range(start,end)
        return sorted(value for value in self.drawn if start<=value<=end) if exclude else []

    def available(self,start,end,exclude=True):
        return end-start+1-len(self.blocked(start,end,exclude))

    def draw(self,start,end,count,exclude=True):
        return self.commit(self.pick(start,end,count,exclude))

    def pick(self,start,end,count,exclude=True):
        blocked=self.blocked(start,end,exclude)
        available=end-start+1-len(blocked)
        if isinstance(count,bool) or not isinstance(count,int) or not 1<=count<=10000:
            raise ValueError('每轮抽取数量须为 1–10000 个。')
        if count>available:raise ValueError(f'当前可抽取 {available} 个号码，抽取数量不能超过此数量。')
        # Sample ranks in the remaining pool; map them to numbers without
        # allocating a potentially trillion-element list or rejection loops.
        ranks=self.random.sample(range(available),count)
        winners=[]
        for rank in ranks:
            low=start+rank;high=low+len(blocked)
            while low<high:
                middle=(low+high)//2
                if middle-start+1-bisect_right(blocked,middle)<rank+1:low=middle+1
                else:high=middle
            winners.append(low)
        return winners


class WheelLottery:
    """Weighted single-item draw for wheel/roulette mode."""
    def __init__(self):
        self.drawn=set()
        self.winners=[]
        self.history=[]
        self.rounds=0
        self.random=secrets.SystemRandom()

    @staticmethod
    def validate_items(items):
        cleaned=[]
        for raw_name,raw_weight in items:
            name=str(raw_name).strip()
            if not name:raise ValueError('选项名称不能为空。')
            try:weight=float(raw_weight)
            except (TypeError,ValueError):raise ValueError(f'“{name}”的比例必须是大于 0 的数字。') from None
            if not (weight>0) or weight==float('inf'):
                raise ValueError(f'“{name}”的比例必须大于 0。')
            cleaned.append((name,weight))
        if not cleaned:raise ValueError('请至少添加一个轮盘选项。')
        return cleaned

    def eligible(self,items,exclude=False):
        cleaned=self.validate_items(items)
        if not exclude:
            return cleaned
        return [(name,weight) for name,weight in cleaned if name not in self.drawn]

    def pick(self,items,exclude=False):
        pool=self.eligible(items,exclude)
        if not pool:
            raise ValueError('当前轮盘选项已全部抽完，请重置或关闭排除。')
        total=sum(weight for _,weight in pool)
        target=self.random.uniform(0,total)
        upto=0.0
        for index,(name,weight) in enumerate(pool):
            upto+=weight
            if target<=upto or index==len(pool)-1:
                return index,name
        return len(pool)-1,pool[-1][0]

    def commit(self,winner):
        if isinstance(winner,(list,tuple)):
            winner=winner[0]
        self.winners=[winner]
        self.drawn.add(winner)
        self.history.append(winner)
        self.rounds+=1
        return list(self.winners)

    def reset(self):
        self.drawn.clear();self.winners=[];self.history=[];self.rounds=0


class RollingDraw:
    """Immutable draw settings during animation; commit only once on reveal."""
    def __init__(self):
        self.state='idle'
        self.values=[]

    @property
    def busy(self):return self.state in ('rolling','revealing')

    def start(self,model,picker,count):
        if self.busy:raise ValueError('本轮抽奖正在进行。')
        preview=picker(min(count,12))
        # Validate the requested count before animation without changing history.
        if count>12:picker(count)
        self.model,self.picker,self.count=model,picker,count
        self.values=preview;self.state='rolling'

    def spin(self):
        if self.busy:self.values=self.picker(min(self.count,12))
        return self.values

    def stop(self):
        if self.state!='rolling':return False
        self.state='revealing';return True

    def reveal(self):
        if self.state!='revealing':return False
        self.values=self.model.commit(self.picker(self.count))
        self.state='finished';return True

    def cancel(self):
        if not self.busy:return False
        self.state='idle';self.values=[];return True
