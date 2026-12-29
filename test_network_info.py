import unittest
from unittest.mock import patch,MagicMock
import network_info as net

class NetworkInfoTests(unittest.TestCase):
    def test_ipv6_diagnostic_distinguishes_global_and_local(self):
        local={'adapters':[{'enabled':True,'ipv6':['fe80::1%12','fd00::1']}]}
        addresses,message=net.ipv6_summary(local)
        self.assertEqual(addresses,[])
        self.assertIn('未检测到全局地址',message)
        local['adapters'][0]['ipv6'].append('2606:4700:4700::1111')
        addresses,message=net.ipv6_summary(local)
        self.assertEqual(addresses,['2606:4700:4700::1111'])
        self.assertIn('仍需外部验证',message)

    def test_ipv6_detection_varies_by_machine_and_ignores_disabled_adapters(self):
        for addresses,expected in [([],[]),(['fe80::1%5'],[]),(['fd00::1234'],[]),(['2606:4700:4700::1111'],['2606:4700:4700::1111'])]:
            local={'adapters':[{'enabled':True,'ipv6':addresses},{'enabled':False,'ipv6':['2001:4860:4860::8888']}]}
            self.assertEqual(net.ipv6_summary(local)[0],expected)

    def test_ipv6_fails_over_without_returning_local_candidate_as_verified(self):
        response=MagicMock();response.__enter__.return_value=response
        response.status=200;response.read.return_value=b'2606:4700:4700::1111'
        opener=MagicMock();opener.open.side_effect=[TimeoutError(),response]
        with patch('network_info.urllib.request.build_opener',return_value=opener):
            self.assertEqual(net.public_ip(6),'2606:4700:4700::1111')
            self.assertEqual(opener.open.call_count,2)
        opener.open.side_effect=TimeoutError()
        with patch('network_info.urllib.request.build_opener',return_value=opener):
            with self.assertRaises(net.PublicIPLookupError):net.public_ip(6)
    def test_adapters_ipv6_scope_missing_fields_and_disconnected(self):
        rows=net.normalize_adapters([{'name':'offline','enabled':False}, {'name':'Wi-Fi','enabled':True,'ips':['192.168.1.2','fe80::1%12','invalid'],'dns':'1.1.1.1','gateways':None}])
        self.assertEqual(rows[0]['ipv4'],['192.168.1.2'])
        self.assertEqual(rows[0]['ipv6'],['fe80::1%12'])
        self.assertEqual(rows[0]['dns'],['1.1.1.1'])
        self.assertEqual(dict(net.adapter_details(rows[1]))['默认网关'],'未配置')
        self.assertEqual(net.normalize_adapters([]),[])

    def test_public_ip_validates_family_and_bad_responses(self):
        self.assertEqual(net.parse_public_ip(b'{"ip":"8.8.8.8"}',4),'8.8.8.8')
        self.assertEqual(net.parse_public_ip(b'{"data":{"ip":"8.8.4.4"}}',4),'8.8.4.4')
        self.assertEqual(net.parse_public_ip(b'8.8.8.8\n',4),'8.8.8.8')
        for body,version in [(b'8.8.8.8',6),(b'<html>error</html>',4),(b'192.168.1.1',4),(b'{"data":{}}',4)]:
            with self.assertRaises(ValueError):net.parse_public_ip(body,version)

    def test_public_ip_falls_back_and_disables_proxy(self):
        response=MagicMock();response.__enter__.return_value=response
        response.status=200;response.read.return_value=b'8.8.8.8'
        opener=MagicMock();opener.open.side_effect=[TimeoutError(),response]
        with patch('network_info.urllib.request.build_opener',return_value=opener),patch('network_info.urllib.request.ProxyHandler') as proxy:
            self.assertEqual(net.public_ip(4),'8.8.8.8')
            proxy.assert_called_once_with({})
            self.assertEqual(opener.open.call_count,2)
            self.assertEqual(opener.open.call_args.kwargs['timeout'],4)

    def test_public_ip_all_services_fail_with_actionable_error(self):
        opener=MagicMock();opener.open.side_effect=TimeoutError()
        with patch('network_info.urllib.request.build_opener',return_value=opener):
            with self.assertRaises(net.PublicIPLookupError) as error:net.public_ip(4)
            self.assertIn('4 个服务',str(error.exception))
            self.assertEqual(opener.open.call_count,4)

    def test_overseas_backup_runs_after_domestic_failures(self):
        response=MagicMock();response.__enter__.return_value=response
        response.status=200;response.read.return_value=b'{"ip":"8.8.4.4"}'
        opener=MagicMock();opener.open.side_effect=[TimeoutError(),TimeoutError(),TimeoutError(),response]
        with patch('network_info.urllib.request.build_opener',return_value=opener):
            self.assertEqual(net.public_ip(4),'8.8.4.4')
            self.assertEqual(opener.open.call_count,4)
            self.assertEqual(opener.open.call_args.args[0].full_url,'https://api.ipify.org?format=json')

if __name__=='__main__':unittest.main()
