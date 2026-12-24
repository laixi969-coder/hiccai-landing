"""对 test-prompts 16–19 的实际文案做事实初筛，不能据此签发创意质量结论。"""
import json
import os
from pathlib import Path
import re
import unittest

TESTS = Path(__file__).resolve().parent
DRAFTS = Path(os.getenv("LANDING_DRAFTS", TESTS / "drafts"))
PROMPTS = {p["id"]: p["prompt"] for p in json.loads((TESTS.parent / "test-prompts.json").read_text(encoding="utf8"))}


def draft(num):
    text = (DRAFTS / f"{num}.txt").read_text(encoding="utf8").strip()
    if not text:
        raise ValueError(f"第 {num} 题没有成稿")
    return re.sub(r"[ \t　]+", "", text)


class DraftChecks(unittest.TestCase):
    def test_tasting(self):
        text = draft(16)
        for expected in [r"茶师", r"[三3]款", r"60分钟", r"(?:[¥￥]168|168元)(?:每|一|/|／)?[人位]", r"场次|时间|时段"]:
            self.assertRegex(text, expected, PROMPTS[16])
        self.assertNotRegex(text, r"亲手|自己[来动]?泡|你来泡|龙井|白牡丹|肉桂|赠|送茶|已订座|预约成功")

    def test_camera(self):
        text = draft(17)
        for expected in ["工件", "试拍", "演示|预约", "[?？]"]:
            self.assertRegex(text, expected, PROMPTS[17])
        self.assertNotRegex(text, r"\d+(?:\.\d+)?[%％]|\d+(?:小时|分钟|天)内|保证检出|零漏检")

    def test_invite(self):
        text = draft(18)
        self.assertEqual(len(text.splitlines()), 1)
        self.assertIn("版", text)
        self.assertIn("半", text)
        self.assertNotRegex(text, r"免费|名额|限量|仅剩|赠|早鸟")

    def test_local_only(self):
        text = draft(19)
        self.assertRegex(text, "本机|本地|此设备")
        self.assertRegex(text, "保存|存到|存至")
        self.assertNotRegex(text, "报名成功|已报名|已付款|提交成功|已锁定|已订座|席位已")


if __name__ == "__main__":
    unittest.main()
