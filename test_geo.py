import unittest
from unittest.mock import MagicMock,patch
import network_info as n

class GeoTests(unittest.TestCase):
    def setUp(self):n._GEO_CACHE.clear()

    def test_ipip_and_ip_matching(self):
        payload={'data':{'ip':'8.8.8.8','location':['美国','加利福尼亚','山景城','','Google']}}
        data=n.parse_geo(payload,'IPIP','8.8.8.8')
        self.assertIn('山景城',n.geo_text(data))
        with self.assertRaises(ValueError):n.parse_geo(payload,'IPIP','8.8.4.4')

    def test_cache_no_network_and_private_ip_block(self):
        data={'country':'美国','region':'','city':'','isp':'','source':'test'}
        n.remember_geo('8.8.8.8',data)
        with patch('network_info.urllib.request.build_opener') as opener:
            self.assertEqual(n.lookup_geo('8.8.8.8'),data);opener.assert_not_called()
        with self.assertRaises(ValueError):n.lookup_geo('192.168.1.1')
        self.assertIn('城市未提供',n.geo_text(data))

    def test_ipv6_lookup_fallback_over_ipv4_transport(self):
        response=MagicMock();response.__enter__.return_value=response;response.status=200
        response.read.return_value=b'{"ipAddress":"2606:4700:4700::1111","countryName":"Australia","regionName":"","cityName":"Sydney"}'
        opener=MagicMock();opener.open.side_effect=[TimeoutError(),response]
        with patch('network_info.urllib.request.build_opener',return_value=opener):
            result=n.lookup_geo('2606:4700:4700::1111')
        self.assertEqual(result['city'],'Sydney');self.assertEqual(result['source'],'FreeIPAPI')
        self.assertEqual(opener.open.call_count,2)

if __name__=='__main__':unittest.main()
