"""
Unit tests for validation module.
Tests all validation functions with various edge cases.
"""

import unittest
from validation import (
    is_valid_ipv4,
    is_valid_hostname,
    is_valid_hostname_or_ip,
    sanitize_port,
    sanitize_filename,
    validate_target_and_port
)


class TestIPv4Validation(unittest.TestCase):
    """Test is_valid_ipv4 function."""
    
    def test_valid_ipv4_addresses(self):
        """Test valid IPv4 addresses."""
        valid_ips = [
            "0.0.0.0",
            "127.0.0.1",
            "192.168.1.1",
            "8.8.8.8",
            "255.255.255.255",
            "10.0.0.1",
            "172.16.0.1",
        ]
        for ip in valid_ips:
            with self.subTest(ip=ip):
                self.assertTrue(is_valid_ipv4(ip), f"Expected {ip} to be valid")
    
    def test_invalid_ipv4_addresses(self):
        """Test invalid IPv4 addresses."""
        invalid_ips = [
            "256.1.1.1",  # Octet too high
            "1.1.1",  # Too few octets
            "1.1.1.1.1",  # Too many octets
            "a.b.c.d",  # Non-numeric
            "192.168.1.1.1",  # Extra octet
            "192.168..1",  # Missing octet
            "192.168. 1.1",  # Space
            "",  # Empty
            None,  # None
            "192.168.1.256",  # Octet out of range
        ]
        for ip in invalid_ips:
            with self.subTest(ip=ip):
                self.assertFalse(is_valid_ipv4(ip), f"Expected {ip} to be invalid")


class TestHostnameValidation(unittest.TestCase):
    """Test is_valid_hostname function."""
    
    def test_valid_hostnames(self):
        """Test valid hostnames."""
        valid_hostnames = [
            "localhost",
            "example.com",
            "sub.example.com",
            "api-server",
            "server1",
            "a",
            "test-123",
            "my-server.example.co.uk",
            "xn--nxasmq6b.com",  # IDN-like (though not fully tested)
        ]
        for hostname in valid_hostnames:
            with self.subTest(hostname=hostname):
                self.assertTrue(
                    is_valid_hostname(hostname),
                    f"Expected {hostname} to be valid"
                )
    
    def test_invalid_hostnames(self):
        """Test invalid hostnames."""
        invalid_hostnames = [
            "",  # Empty
            None,  # None
            "-example",  # Starts with hyphen
            "example-",  # Ends with hyphen
            "ex ample",  # Contains space
            "example..com",  # Double dot
            "example.com.",  # Trailing dot (not standard)
            "a" * 64,  # Label too long (>63 chars)
            "a" * 300,  # Total too long (>253 chars)
            "example_.com",  # Invalid character
        ]
        for hostname in invalid_hostnames:
            with self.subTest(hostname=hostname):
                self.assertFalse(
                    is_valid_hostname(hostname),
                    f"Expected {hostname} to be invalid"
                )


class TestHostnameOrIPValidation(unittest.TestCase):
    """Test is_valid_hostname_or_ip function."""
    
    def test_valid_hostnames_or_ips(self):
        """Test valid hostnames and IPs."""
        valid = [
            "8.8.8.8",
            "localhost",
            "example.com",
            "192.168.1.1",
            "google.com",
        ]
        for target in valid:
            with self.subTest(target=target):
                self.assertTrue(
                    is_valid_hostname_or_ip(target),
                    f"Expected {target} to be valid"
                )
    
    def test_invalid_hostnames_or_ips(self):
        """Test invalid hostnames and IPs."""
        invalid = [
            "",
            None,
            "-invalid.com",
            "example..com",
        ]
        for target in invalid:
            with self.subTest(target=target):
                self.assertFalse(
                    is_valid_hostname_or_ip(target),
                    f"Expected {target} to be invalid"
                )


class TestPortValidation(unittest.TestCase):
    """Test sanitize_port function."""
    
    def test_valid_ports(self):
        """Test valid port numbers."""
        valid_ports = [
            ("1", 1),
            ("80", 80),
            ("443", 443),
            ("3306", 3306),
            ("65535", 65535),
            (80, 80),  # Integer input
            (443, 443),
            (" 8080 ", 8080),  # String with whitespace
        ]
        for port_input, expected in valid_ports:
            with self.subTest(port_input=port_input):
                result = sanitize_port(port_input)
                self.assertEqual(result, expected, f"Expected {port_input} to convert to {expected}")
    
    def test_invalid_ports(self):
        """Test invalid port numbers."""
        invalid_ports = [
            "",  # Empty string
            None,  # None
            0,  # Below range
            "0",  # Below range as string
            65536,  # Above range
            "65536",  # Above range as string
            "abc",  # Non-numeric
            "-1",  # Negative
            "1.5",  # Float
            "80 80",  # Multiple values
        ]
        for port_input in invalid_ports:
            with self.subTest(port_input=port_input):
                result = sanitize_port(port_input)
                self.assertIsNone(result, f"Expected {port_input} to return None")
    
    def test_port_edge_cases(self):
        """Test port edge cases."""
        # Boundary values
        self.assertEqual(sanitize_port(1), 1)
        self.assertEqual(sanitize_port(65535), 65535)
        # Just outside boundaries
        self.assertIsNone(sanitize_port(0))
        self.assertIsNone(sanitize_port(65536))


class TestFilenameValidation(unittest.TestCase):
    """Test sanitize_filename function."""
    
    def test_valid_filenames(self):
        """Test filenames that should pass through mostly unchanged."""
        filenames = [
            ("normal.txt", "normal.txt"),
            ("my-file", "my-file"),
            ("test_123", "test_123"),
        ]
        for filename, expected in filenames:
            with self.subTest(filename=filename):
                result = sanitize_filename(filename)
                self.assertEqual(result, expected)
    
    def test_invalid_characters_removed(self):
        """Test that invalid characters are removed."""
        filenames = [
            ("file<name>", "file_name"),
            ('file"name', "file_name"),
            ("file|name", "file_name"),
            ("file*name", "file_name"),
            ("file:name", "file_name"),
            ("file/name", "file_name"),
            ("file\\name", "file_name"),
            ("file?name", "file_name"),
        ]
        for filename, expected in filenames:
            with self.subTest(filename=filename):
                result = sanitize_filename(filename)
                self.assertEqual(result, expected)
    
    def test_multiple_underscores_collapsed(self):
        """Test that multiple consecutive underscores are collapsed."""
        result = sanitize_filename("file___name")
        self.assertEqual(result, "file_name")
    
    def test_leading_trailing_stripped(self):
        """Test that leading/trailing underscores and spaces are stripped."""
        filenames = [
            ("_filename_", "filename"),
            ("  filename  ", "filename"),
            ("_  filename  _", "filename"),
        ]
        for filename, expected in filenames:
            with self.subTest(filename=filename):
                result = sanitize_filename(filename)
                self.assertEqual(result, expected)
    
    def test_length_limit(self):
        """Test that filename is limited to max length."""
        long_name = "a" * 300
        result = sanitize_filename(long_name)
        self.assertLessEqual(len(result), 200)
    
    def test_control_characters_removed(self):
        """Test that control characters are removed."""
        filename = "file\x00name\x1fname"
        result = sanitize_filename(filename)
        self.assertNotIn("\x00", result)
        self.assertNotIn("\x1f", result)
    
    def test_empty_after_sanitization(self):
        """Test that completely invalid filename returns 'unknown'."""
        result = sanitize_filename("***")
        self.assertEqual(result, "unknown")
    
    def test_non_string_input(self):
        """Test that non-string input returns 'unknown'."""
        self.assertEqual(sanitize_filename(None), "unknown")
        self.assertEqual(sanitize_filename(123), "unknown")


class TestValidateTargetAndPort(unittest.TestCase):
    """Test validate_target_and_port function."""
    
    def test_valid_target_and_port(self):
        """Test valid target and port combinations."""
        valid_cases = [
            ("8.8.8.8", "80"),
            ("localhost", "443"),
            ("example.com", 8080),
            ("192.168.1.1", None),
            ("google.com", ""),
        ]
        for target, port in valid_cases:
            with self.subTest(target=target, port=port):
                is_valid, error_msg = validate_target_and_port(target, port)
                self.assertTrue(is_valid, f"Expected valid but got: {error_msg}")
                self.assertIsNone(error_msg)
    
    def test_invalid_target(self):
        """Test invalid targets."""
        invalid_targets = [
            ("", None),
            (None, None),
            ("-invalid.com", None),
        ]
        for target, port in invalid_targets:
            with self.subTest(target=target):
                is_valid, error_msg = validate_target_and_port(target, port)
                self.assertFalse(is_valid)
                self.assertIsNotNone(error_msg)
    
    def test_invalid_port(self):
        """Test invalid ports with valid targets."""
        invalid_ports = [
            ("8.8.8.8", "65536"),
            ("localhost", 0),
            ("example.com", "abc"),
        ]
        for target, port in invalid_ports:
            with self.subTest(target=target, port=port):
                is_valid, error_msg = validate_target_and_port(target, port)
                self.assertFalse(is_valid)
                self.assertIsNotNone(error_msg)
                self.assertIn("port", error_msg.lower())
    
    def test_error_messages(self):
        """Test that error messages are descriptive."""
        # Empty target
        is_valid, error_msg = validate_target_and_port("", None)
        self.assertFalse(is_valid)
        self.assertIn("empty", error_msg.lower())
        
        # Invalid target
        is_valid, error_msg = validate_target_and_port("-invalid.com", None)
        self.assertFalse(is_valid)
        self.assertIn("invalid", error_msg.lower())
        
        # Invalid port
        is_valid, error_msg = validate_target_and_port("8.8.8.8", "99999")
        self.assertFalse(is_valid)
        self.assertIn("port", error_msg.lower())


class TestIntegrationScenarios(unittest.TestCase):
    """Test real-world usage scenarios."""
    
    def test_ping_google_dns(self):
        """Test scenario: ping Google's DNS."""
        target = "8.8.8.8"
        is_valid, error = validate_target_and_port(target)
        self.assertTrue(is_valid)
        self.assertIsNone(error)
    
    def test_tcp_port_check_with_hostname(self):
        """Test scenario: TCP port check with hostname."""
        target = "example.com"
        port = "443"
        is_valid, error = validate_target_and_port(target, port)
        self.assertTrue(is_valid)
        self.assertIsNone(error)
    
    def test_filename_from_hostname(self):
        """Test scenario: create log filename from hostname."""
        hostname = "my-server:8080"  # Invalid chars
        sanitized = sanitize_filename(hostname)
        self.assertNotIn(":", sanitized)
        self.assertNotIn("/", sanitized)
        self.assertTrue(len(sanitized) > 0)
    
    def test_port_from_user_input(self):
        """Test scenario: port from user text entry."""
        user_input = " 3306 "
        port = sanitize_port(user_input)
        self.assertEqual(port, 3306)
    
    def test_multiple_validation_errors(self):
        """Test scenario: multiple errors (bad target and port)."""
        is_valid, error = validate_target_and_port("bad..hostname", "99999")
        self.assertFalse(is_valid)
        # Should report target error first
        self.assertIn("hostname", error.lower())


if __name__ == "__main__":
    unittest.main()
