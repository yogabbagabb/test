from functools import total_ordering

@total_ordering
class IPv4Address:
    
    def __init__(self, str_address):
        self.str_address = str_address
        self.bit_str = self._convert_str_to_rep()

    def _convert_str_to_rep(self) -> int:
        components = self.str_address.split(".")
        bit_string = 0
        for idx, component in enumerate(reversed(components)):
            bit_string |= int(component) << (8 * idx)
        return bit_string

    def convert_rep_to_str(self):
        components = []
        for i in range(4):
            mask = ((2**8-1) << i * 8)
            unadjusted_result = self.bit_str & mask
            adjusted_result = unadjusted_result >> (i * 8)
            components.append(str(adjusted_result))
        return ".".join(list(reversed(components)))
    
    @classmethod
    def static_convert_rep_to_str(cls, bit_str):
        components = []
        for i in range(4):
            mask = ((2**8-1) << i * 8)
            unadjusted_result = bit_str & mask
            adjusted_result = unadjusted_result >> (i * 8)
            components.append(str(adjusted_result))
        return ".".join(list(reversed(components)))
            

    def add(self, num: int) -> None:
        self.bit_str += num

    def __lt__(self, other):
        return self.bit_str < other.bit_str

    def __eq__(self, other):
        return self.bit_str == other.bit_str





class IPv4Iterator:
    def __init__(self, start_ip: str, end_ip: str, increasing: bool=True, cidr_string=None):
        """Initializes the iterator to start at start_ip and end at end_ip (inclusive)."""
        if cidr_string:
            regular_str, mask = cidr_string.split("/")
            mask = int(mask)
            ip_address = IPv4Address(regular_str)
            num_representation = ip_address._convert_str_to_rep()
            first_mask = ((2 ** mask) - 1) << (32 - mask)
            second_mask = (2 ** (32 - mask) - 1)
            first_address = num_representation & first_mask 
            second_address = first_address | second_mask
            self.start_ip = IPv4Address(IPv4Address.static_convert_rep_to_str(first_address))
            self.current_ip = IPv4Address(IPv4Address.static_convert_rep_to_str(first_address))
            self.end_ip = IPv4Address(IPv4Address.static_convert_rep_to_str(second_address))
        else:
            self.start_ip = IPv4Address(start_ip)
            self.current_ip = IPv4Address(start_ip)
            self.end_ip = IPv4Address(end_ip)

        if increasing:
            if not self.start_ip <= self.end_ip:
                raise ValueError()
        else:
            if not self.start_ip >= self.end_ip:
                raise ValueError()

        self.increasing = increasing

    def hasNext(self) -> bool:
        """Returns True if there is another IP in the range, else False."""
        if self.increasing:
            return self.current_ip <= self.end_ip
        else:
            return self.current_ip >= self.end_ip

    def next(self) -> str:
        """Returns the next IP in the range. Raises StopIteration if no more IPs."""

        if self.increasing and self.current_ip > self.end_ip:
            raise StopIteration
        
        if not self.increasing and self.current_ip < self.end_ip:
            raise StopIteration
        
        if self.hasNext():
            from copy import deepcopy
            to_return: IPv4Address = deepcopy(self.current_ip)
            self.current_ip.add(1 if self.increasing else -1)
            return to_return.convert_rep_to_str()

            
if __name__ == "__main__":
    # a = IPv4Address("255.255.255.124")
    # print(a.convert_rep_to_str())
    # print(a._convert_str_to_rep())
    a = IPv4Iterator(None, None, True, "192.168.1.0/26")
    print(a.current_ip.convert_rep_to_str())
    print(a.end_ip.convert_rep_to_str())
    