import unittest
from unittest.mock import patch, MagicMock
from urllib.error import HTTPError
import player


def replies(page,api):
    def respond(request,**kwargs):
        result=page if request.full_url.startswith(player.LATEST) else api
        if isinstance(result,Exception): raise result
        return result
    return respond


class Updates(unittest.TestCase):
    def test_release_redirect(self):
        page=MagicMock()
        page.__enter__.return_value.geturl.return_value=player.LATEST.replace('latest','tag/v1.10.0')
        with patch('urllib.request.urlopen',side_effect=replies(page,TimeoutError())) as request:
            player.check_version()
            self.assertEqual(player.update,'Доступна 1.10.0')
            self.assertEqual(request.call_count,2)

    def test_api_fallback(self):
        api=MagicMock()
        api.__enter__.return_value.read.return_value=b'{"tag_name":"v1.4.2"}'
        with patch('urllib.request.urlopen',side_effect=replies(TimeoutError(),api)):
            self.assertEqual(player.latest_tag(),'1.4.2')

    def test_rate_limit(self):
        err=HTTPError('https://api.github.com',403,'rate limit exceeded',{},None)
        with patch('urllib.request.urlopen',side_effect=replies(TimeoutError(),err)):
            player.check_version()
            self.assertIn('Лимит',player.update)

    def test_compare_sources(self):
        page,api=MagicMock(),MagicMock()
        page.__enter__.return_value.geturl.return_value=player.RELEASES+'/tag/v1.5.0'
        api.__enter__.return_value.read.return_value=b'{"tag_name":"v1.7.0"}'
        with patch('urllib.request.urlopen',side_effect=replies(page,api)) as request:
            player.check_version()
            self.assertTrue(player.last_success)
            self.assertTrue(player.download_url().endswith('/v1.7.0/KnifeHit-1.7.0.exe'))
            for call in request.call_args_list:
                self.assertIn('?check=',call.args[0].full_url)
