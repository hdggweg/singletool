import unittest
from lottery import Lottery,NumberLottery,WheelLottery,RollingDraw,parse_names,parse_import_names,parse_wheel_text,format_draw_number
from itertools import combinations
from search_utils import rank_records


class LotteryTests(unittest.TestCase):
    def test_names_trim_blank_and_deduplicate_without_splitting_names(self):
        self.assertEqual(parse_names(' 张三 \r\n\n李四\n张三\n Alice Smith \n'),(['张三','李四','Alice Smith'],1))

    def test_draw_unique_members_from_full_pool(self):
        lottery=Lottery()
        names=['张三','李四','王五','赵六']
        winners=lottery.draw('\n'.join(names),4)
        self.assertEqual(set(winners),set(names))
        self.assertEqual(len(winners),len(set(winners)))
        winners.clear()
        self.assertEqual(len(lottery.winners),4)

    def test_exclusion_across_rounds_and_exhaustion(self):
        lottery=Lottery();text='甲\n乙\n丙'
        one=lottery.draw(text,2);two=lottery.draw(text,1)
        self.assertTrue(set(one).isdisjoint(two))
        self.assertEqual(len(lottery.drawn),3)
        with self.assertRaises(ValueError):lottery.draw(text,1)
        self.assertEqual(lottery.rounds,2)
        self.assertEqual(lottery.winners,two)

    def test_allow_winning_again_but_not_twice_in_same_round(self):
        lottery=Lottery();lottery.draw('甲\n甲\n乙',2)
        self.assertEqual(set(lottery.draw('甲\n乙',2,exclude=False)),{'甲','乙'})
        self.assertEqual(lottery.rounds,2)

    def test_invalid_draw_never_changes_previous_result(self):
        lottery=Lottery();previous=lottery.draw('甲\n乙',1)
        for count in [0,-1,3,1.2,'1',True]:
            with self.subTest(count=count),self.assertRaises(ValueError):lottery.draw('甲\n乙',count)
            self.assertEqual(lottery.winners,previous)
            self.assertEqual(lottery.rounds,1)
        with self.assertRaises(ValueError):lottery.draw('\n  \n',1)

    def test_edited_list_keeps_exclusion_and_reset_restores_pool(self):
        lottery=Lottery();lottery.draw('甲',1)
        self.assertEqual(lottery.eligible(['甲','乙']),['乙'])
        self.assertEqual(lottery.draw('甲\n乙',1),['乙'])
        lottery.reset()
        self.assertEqual(lottery.drawn,set())
        self.assertEqual(lottery.winners,[])
        self.assertEqual(lottery.rounds,0)
        self.assertEqual(set(lottery.draw('甲\n乙',2)),{'甲','乙'})

    def test_search_by_name_pinyin_initials_and_alias(self):
        from app import TOOLS
        records=[{'name':name,'description':description,'category':category,'builder':builder}
                 for category,name,description,builder in TOOLS]
        for query in ['随机抽奖','choujiang','cj','抽签','lottery']:
            with self.subTest(query=query):
                self.assertEqual(rank_records(records,query)[0]['builder'],'lottery_page')


class NumberLotteryTests(unittest.TestCase):
    def test_inclusive_bounds_and_exclusion_across_rounds(self):
        lottery=NumberLottery()
        first=lottery.draw(1,10,6);second=lottery.draw(1,10,4)
        self.assertTrue(set(first).isdisjoint(second))
        self.assertEqual(set(first+second),set(range(1,11)))
        self.assertEqual(lottery.available(1,10),0)
        with self.assertRaises(ValueError):lottery.draw(1,10,1)

    def test_rank_mapping_with_every_small_exclusion_pattern(self):
        for count in range(6):
            for blocked in combinations(range(10,15),count):
                with self.subTest(blocked=blocked):
                    lottery=NumberLottery();lottery.drawn=set(blocked)|{1,20}
                    remaining=set(range(10,15))-set(blocked)
                    self.assertEqual(lottery.available(10,14),len(remaining))
                    if remaining:self.assertEqual(set(lottery.draw(10,14,len(remaining))),remaining)

    def test_large_range_does_not_require_enumerating_pool(self):
        lottery=NumberLottery();lottery.drawn={1,2,999_999_999_999}
        winners=lottery.draw(1,999_999_999_999,10)
        self.assertEqual(len(set(winners)),10)
        self.assertTrue(all(3<=value<999_999_999_999 for value in winners))

    def test_repeated_rounds_range_changes_and_reset(self):
        lottery=NumberLottery();self.assertEqual(lottery.draw(0,0,1),[0])
        self.assertEqual(lottery.draw(0,0,1,False),[0])
        self.assertEqual(lottery.available(1,3),3)
        lottery.draw(1,3,3)
        self.assertEqual(lottery.available(0,3),0)
        lottery.reset()
        self.assertEqual(lottery.available(0,3),4)
        self.assertEqual(lottery.rounds,0)

    def test_invalid_inputs_do_not_change_results(self):
        lottery=NumberLottery();previous=lottery.draw(1,3,1)
        for start,end,count in [(2,1,1),(-1,3,1),(1,10**12,1),('1',3,1),
                                (0,False,1),(1,3,0),(1,3,4),(1,3,1.1),(1,20000,10001)]:
            with self.subTest(start=start,end=end,count=count),self.assertRaises(ValueError):
                lottery.draw(start,end,count)
            self.assertEqual(lottery.winners,previous)
            self.assertEqual(lottery.rounds,1)


class RollingDrawTests(unittest.TestCase):
    def test_spinning_does_not_commit_and_reveal_commits_once(self):
        model=NumberLottery();roll=RollingDraw()
        roll.start(model,lambda n:model.pick(1,100,n),10)
        for _ in range(5):self.assertEqual(len(set(roll.spin())),10)
        self.assertEqual(model.drawn,set());self.assertEqual(model.rounds,0)
        self.assertTrue(roll.stop());self.assertFalse(roll.stop())
        self.assertTrue(roll.reveal());self.assertFalse(roll.reveal())
        self.assertEqual(model.rounds,1);self.assertEqual(set(roll.values),model.drawn)

    def test_cancel_does_not_change_previous_winners(self):
        model=Lottery();previous=model.draw('甲\n乙\n丙',1)
        roll=RollingDraw();roll.start(model,lambda n:model.pick('甲\n乙\n丙',n),1)
        roll.cancel()
        self.assertFalse(roll.busy);self.assertFalse(roll.reveal())
        self.assertEqual(model.winners,previous);self.assertEqual(model.rounds,1)

    def test_invalid_round_and_double_start_do_not_change_state(self):
        model=NumberLottery();roll=RollingDraw()
        with self.assertRaises(ValueError):roll.start(model,lambda n:model.pick(1,5,n),20)
        self.assertEqual(roll.state,'idle');self.assertEqual(model.rounds,0)
        roll.start(model,lambda n:model.pick(1,5,n),2)
        with self.assertRaises(ValueError):roll.start(model,lambda n:model.pick(1,5,n),1)
        self.assertEqual(roll.count,2)

    def test_large_batch_has_bounded_preview_and_complete_results(self):
        model=NumberLottery();roll=RollingDraw()
        roll.start(model,lambda n:model.pick(1,500,n),100)
        self.assertEqual(len(roll.values),12)
        roll.stop();roll.reveal()
        self.assertEqual(len(roll.values),100)
        self.assertEqual(len(model.drawn),100)


class WheelLotteryTests(unittest.TestCase):
    def test_validate_and_weighted_pick_respects_proportions(self):
        wheel=WheelLottery()
        items=[('大奖',1),('小奖',99)]
        counts={'大奖':0,'小奖':0}
        for _ in range(400):
            _,name=wheel.pick(items)
            counts[name]+=1
        self.assertGreater(counts['小奖'],counts['大奖'])

    def test_invalid_wheel_items_raise_value_error(self):
        wheel=WheelLottery()
        for bad in [[], [('',10)], [('A',0)], [('A',-5)], [('A','abc')], [('A','inf')]]:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                wheel.pick(bad)

    def test_commit_and_reset_history(self):
        wheel=WheelLottery()
        self.assertEqual(wheel.commit('一等奖'),['一等奖'])
        self.assertEqual(wheel.commit('二等奖'),['二等奖'])
        self.assertEqual(wheel.rounds,2)
        self.assertEqual(wheel.history,['一等奖','二等奖'])
        wheel.reset()
        self.assertEqual(wheel.rounds,0)
        self.assertEqual(wheel.winners,[])
        self.assertEqual(wheel.history,[])

    def test_wheel_exclusion_and_exhaustion(self):
        wheel=WheelLottery()
        items=[('甲',1),('乙',1)]
        _,first=wheel.pick(items,exclude=True)
        wheel.commit(first)
        _,second=wheel.pick(items,exclude=True)
        self.assertNotEqual(first,second)
        wheel.commit(second)
        with self.assertRaises(ValueError):
            wheel.pick(items,exclude=True)
        wheel.reset()
        self.assertEqual(len(wheel.eligible(items,exclude=True)),2)

    def test_batch_parsers_and_number_padding(self):
        self.assertEqual(parse_import_names('张三,1\n李四,2\n张三,3',is_csv=True),['张三','李四'])
        self.assertEqual(parse_wheel_text('一等奖 10\n二等奖:20\n三等奖'),[('一等奖','10'),('二等奖','20'),('三等奖','10.0')])
        self.assertEqual(format_draw_number(7,500,True),'007')
        self.assertEqual(format_draw_number(7,500,False),'7')
