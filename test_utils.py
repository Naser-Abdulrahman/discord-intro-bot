import unittest
import utils
import os

class TestUtils(unittest.TestCase):
    def test_parse_time(self):
        print("Testing parse_time...")
        self.assertEqual(utils.parse_time("10"), 10)
        self.assertEqual(utils.parse_time("00:10"), 10)
        self.assertEqual(utils.parse_time("1:00"), 60)
        self.assertEqual(utils.parse_time("1:01"), 61)
        self.assertEqual(utils.parse_time("1:00:00"), 3600)
        # Test edge cases
        self.assertEqual(utils.parse_time("invalid"), 0)
        self.assertEqual(utils.parse_time(""), 0)

    def test_is_valid_youtube_url(self):
        # Valid single video URLs
        self.assertTrue(utils.is_valid_youtube_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ"))
        self.assertTrue(utils.is_valid_youtube_url("https://youtu.be/dQw4w9WgXcQ"))
        self.assertTrue(utils.is_valid_youtube_url("https://m.youtube.com/watch?v=dQw4w9WgXcQ"))
        self.assertTrue(utils.is_valid_youtube_url("https://music.youtube.com/watch?v=dQw4w9WgXcQ"))
        self.assertTrue(utils.is_valid_youtube_url("https://www.youtube.com/shorts/dQw4w9WgXcQ"))
        self.assertTrue(utils.is_valid_youtube_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=PL123"))

        # Invalid URLs (playlists, other domains, local/file schemes, empty)
        self.assertFalse(utils.is_valid_youtube_url("https://www.youtube.com/playlist?list=PL123"))
        self.assertFalse(utils.is_valid_youtube_url("https://youtu.be/"))
        self.assertFalse(utils.is_valid_youtube_url("https://example.com/watch?v=dQw4w9WgXcQ"))
        self.assertFalse(utils.is_valid_youtube_url("http://127.0.0.1:8080/secret"))
        self.assertFalse(utils.is_valid_youtube_url("file:///C:/Bots/IntroBot/.env"))
        self.assertFalse(utils.is_valid_youtube_url("ftp://youtube.com/watch?v=dQw4w9WgXcQ"))
        self.assertFalse(utils.is_valid_youtube_url("not a url"))
        self.assertFalse(utils.is_valid_youtube_url(""))

    def test_imports(self):
        print("Testing imports...")
        import config
        import download_service
        import main
        self.assertTrue(hasattr(config, 'TOKEN'))
        self.assertEqual(config.PREFIX, 'ib!')
        self.assertTrue(hasattr(download_service, 'download_intro_segment'))
        self.assertIsInstance(main.bot.current_intro_tokens, dict)
        command_names = {cmd.name for cmd in main.bot.commands}
        self.assertTrue({'info', 'assignintro', 'removeintro', 'assignuser'}.issubset(command_names))

if __name__ == '__main__':
    unittest.main()
