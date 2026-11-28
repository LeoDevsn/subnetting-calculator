import ipaddress
import unittest
from ipv4calc.core import calculate, didactic_steps, detailed_steps


class DidacticTests(unittest.TestCase):
    def test_screenshot_uses_original_octet_calculations(self):
        steps = didactic_steps(calculate('192.168.106.25', 22))
        stages = {step['title']: '\n'.join(step['calculations']) for step in steps}
        self.assertIn('24 - 22 = 2', stages['Identificando o octeto'])
        self.assertIn('2 ** 2 = 4', stages['Calculando o bloco'])
        self.assertIn('256 - 4 = 252', stages['Calculando a máscara'])
        self.assertIn('[0, 0, 252, 0]', stages['Montando a máscara'])
        self.assertIn('[255, 255, 252, 0]', stages['Montando a máscara'])
        interval = stages['Calculando o intervalo']
        for formula in ['106 // 4 = 26', '26 × 4 = 104', '104 + 4 - 1 = 107']:
            self.assertIn(formula, interval)
        self.assertIn('[192, 168, 104, 25]', stages['Preparando a rede e o último endereço'])
        self.assertIn('[192, 168, 107, 25]', stages['Preparando a rede e o último endereço'])
        self.assertIn('[192, 168, 104, 0]', stages['Preenchendo os octetos restantes'])
        self.assertIn('[192, 168, 107, 255]', stages['Preenchendo os octetos restantes'])
        text = '\n'.join(detailed_steps(calculate('192.168.106.25', 22)))
        self.assertNotIn('323226', text)
        self.assertNotIn('IPv4 inteiro', text)

    def test_addresses_built_from_lists_match_ipaddress_for_all_prefixes(self):
        for prefix in range(33):
            for ip in ['0.0.0.0', '255.255.255.255', '192.168.106.25']:
                with self.subTest(prefix=prefix, ip=ip):
                    reference = ipaddress.IPv4Network(f'{ip}/{prefix}', strict=False)
                    steps = didactic_steps(calculate(ip, prefix))
                    stage = next(s for s in steps if s['title'] == ('Endereço e hosts' if prefix == 32 else 'Montando os endereços'))
                    self.assertIn(f'Endereço de rede: {reference.network_address}', stage['calculations'])
                    if prefix <= 30:
                        self.assertIn(f'Broadcast: {reference.broadcast_address}', stage['calculations'])
                    elif prefix == 31:
                        self.assertIn(f'Segundo endereço: {reference.broadcast_address}', stage['calculations'])
                    self.assertTrue(all(s['explanation'] and s['calculations'] for s in steps))

    def test_special_prefixes_do_not_subtract_two_hosts(self):
        for prefix in [31, 32]:
            text = '\n'.join(detailed_steps(calculate('10.0.0.1', prefix)))
            self.assertNotIn('Hosts utilizáveis =', text)
            self.assertIn('Broadcast: não se aplica', text)
        for prefix in [8, 16, 24]:
            stages = didactic_steps(calculate('10.20.30.40', prefix))
            text = next(s for s in stages if s['title'] == 'Identificando o octeto')['explanation']
            self.assertIn(f'{prefix // 8 + 1}º', text)
            self.assertIn('8 bits disponíveis', text)


if __name__ == '__main__':
    unittest.main()
