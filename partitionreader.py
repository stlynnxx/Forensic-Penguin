from binaryreader import BinaryReader


class PartitionReader:
    def __init__(self, reader: BinaryReader):
        self.reader = reader
        self.detect_partition_table()

    def extract_entry(self, partition_table, offset, end):
        entry = partition_table[offset:end]
        return entry

    def examine_entry(self, entry):
        boot_indicator = entry[0]
        partition_type = entry[4]
        if partition_type == 0x00:
            return None
        if partition_type == 0xEE:
            # Support for protective MBRs will be added in the future
            print("Protective MBR encountered")
            return None
        if boot_indicator not in (0x00, 0x80):
            raise ValueError("Boot Indicator Error")
        starting_lba = int.from_bytes(
            entry[8:12],
            byteorder="little"
        )
        sector_count = int.from_bytes(
            entry[12:16],
            byteorder="little"
        )
        sector_size = 512

        partition_offset = starting_lba * sector_size
        partition_size = sector_count * sector_size
        data = self.reader.read(partition_offset, 512)
        return {
            "boot_indicator": boot_indicator,
            "partition_type": partition_type,
            "starting_lba": starting_lba,
            "sector_count": sector_count,
            "partition_offset": partition_offset,
            "partition_size": partition_size
        }
    def detect_partition_table(self):
        mbr = self.reader.read(0, 512)
        if len(mbr) != 512:
            raise ValueError("Incomplete MBR Error")
        partition_table = mbr[446:510]
        if len(partition_table) != 64:
            raise ValueError("Incomplete Partition Table Error")
        signature = mbr[510:512]
        if len(signature) != 2:
            raise ValueError("Incomplete signature Error")
        if signature != b"\x55\xAA":
            raise ValueError("Invalid MBR signature")
        entry = self.extract_entry(partition_table, 0, 16)
        self.examine_entry(entry)

