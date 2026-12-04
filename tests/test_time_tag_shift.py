"""Tests for signed 10 ms time tag shifts."""
import unittest

from app.services.time_tag_shift import shift_time_tags


class TimeTagShiftTests(unittest.TestCase):
    def test_example_with_count_prefix(self):
        self.assertEqual(
            shift_time_tags("[1|03:46:34]", 141),
            ("[1|03:47:75]", 1),
        )

    def test_negative_across_minute(self):
        self.assertEqual(
            shift_time_tags("[10|03:00:10] [02:00:00]", -141),
            ("[10|02:58:69] [01:58:59]", 2),
        )

    def test_ruby_and_unprefixed_tags_are_all_shifted(self):
        value = "あ{明日|[1|00:01:00]あ[00:01:50]す＋}[10|00:02:00]\n[00:02:10]"
        result, count = shift_time_tags(value, 50)
        self.assertEqual(result, "あ{明日|[1|00:01:50]あ[00:02:00]す＋}[10|00:02:50]\n[00:02:60]")
        self.assertEqual(count, 4)

    def test_non_tags_are_untouched(self):
        value = "[invalid] 歌詞 [01:12:34] {文字|読み}"
        self.assertEqual(shift_time_tags(value, 0), (value, 1))

    def test_negative_time_rejected_without_partial_result(self):
        with self.assertRaises(ValueError):
            shift_time_tags("[00:00:01] 歌詞 [00:10:00]", -2)

    def test_invalid_seconds_are_not_modified(self):
        self.assertEqual(shift_time_tags("[00:99:20]", 10), ("[00:99:20]", 0))


if __name__ == "__main__":
    unittest.main()
