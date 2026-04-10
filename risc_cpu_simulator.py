
# RISC Pipelined CPU Simulator 

print("FILE LOADED")

NUM_REGS = 8
MEM_SIZE = 1024
CACHE_LINES = 8

# ---------------- CACHE ----------------
class CacheLine:
    def __init__(self):
        self.valid = False
        self.tag = None
        self.data = 0

class Cache:
    def __init__(self):
        self.lines = [CacheLine() for _ in range(CACHE_LINES)]
        self.hits = 0
        self.misses = 0

    def read(self, addr, memory):
        index = addr % CACHE_LINES
        tag = addr // CACHE_LINES
        line = self.lines[index]

        if line.valid and line.tag == tag:
            self.hits += 1
            return line.data
        else:
            self.misses += 1
            line.valid = True
            line.tag = tag
            line.data = memory[addr]
            return line.data

    def write(self, addr, value, memory):
        index = addr % CACHE_LINES
        tag = addr // CACHE_LINES
        line = self.lines[index]

        if line.valid and line.tag == tag:
            self.hits += 1
        else:
            self.misses += 1

        line.valid = True
        line.tag = tag
        line.data = value
        memory[addr] = value

# ---------------- ALU ----------------
class ALU:
    def execute(self, op, a, b):
        if op == "ADD":
            return a + b
        if op == "SUB":
            return a - b
        if op == "MUL":
            return a * b
        if op == "DIV":
            return a // b if b != 0 else 0
        return 0

# ---------------- CPU ----------------
class CPU:
    def __init__(self):
        self.regs = [0] * NUM_REGS
        self.memory = [0] * MEM_SIZE
        self.cache = Cache()
        self.alu = ALU()

        self.PC = 0
        self.cycles = 0
        self.instructions = 0
        self.running = True
        self.interrupt = False

        self.pipeline = {
            "IF": None,
            "ID": None,
            "EX": None,
            "MEM": None,
            "WB": None
        }

    # ---------- FETCH ----------
    def fetch(self, program):
        if self.PC < len(program):
            instr = program[self.PC]
            self.PC += 1
            return instr
        return None

    # ---------- DECODE ----------
    def decode(self, instr):
        return instr.split()

    # ---------- EXECUTE ----------
    def execute(self, instr):
        if instr is None:
            return

        op = instr[0]

        if op == "LOAD":
            r = int(instr[1][1])
            addr = int(instr[2])
            self.regs[r] = self.cache.read(addr, self.memory)

        elif op == "STORE":
            r = int(instr[1][1])
            addr = int(instr[2])
            self.cache.write(addr, self.regs[r], self.memory)

        elif op in ("ADD", "SUB", "MUL", "DIV"):
            r1 = int(instr[1][1])
            r2 = int(instr[2][1])
            self.regs[r1] = self.alu.execute(op, self.regs[r1], self.regs[r2])

        elif op == "JMP":
            self.PC = int(instr[1])
            self.flush_pipeline()

        elif op == "BEQ":
            r1 = int(instr[1][1])
            r2 = int(instr[2][1])
            if self.regs[r1] == self.regs[r2]:
                self.PC = int(instr[3])
                self.flush_pipeline()

        elif op == "OUT":
            r = int(instr[1][1])
            print(f"[I/O OUTPUT] -> {self.regs[r]}")
            self.interrupt = True

        elif op == "IN":
            r = int(instr[1][1])
            self.regs[r] = int(input("INPUT: "))

        elif op == "HALT":
            self.running = False

        self.instructions += 1

    # ---------- PIPELINE ----------
    def flush_pipeline(self):
        for k in self.pipeline:
            self.pipeline[k] = None

    def pipeline_step(self, program):
        self.pipeline["WB"] = self.pipeline["MEM"]
        self.pipeline["MEM"] = self.pipeline["EX"]
        self.pipeline["EX"] = self.pipeline["ID"]
        self.pipeline["ID"] = self.pipeline["IF"]
        self.pipeline["IF"] = self.fetch(program)

        if self.pipeline["EX"]:
            decoded = self.decode(self.pipeline["EX"])
            self.execute(decoded)

        self.cycles += 1
        print(f"Cycle {self.cycles}: {self.pipeline}")

    # ---------- INTERRUPT ----------
    def handle_interrupt(self):
        print("[INTERRUPT] I/O completed")
        self.interrupt = False

    # ---------- RUN ----------
    def run(self, program):
        print("\n--- CPU Execution Started ---\n")

        while self.running or any(stage is not None for stage in self.pipeline.values()):
            self.pipeline_step(program)
            if self.interrupt:
                self.handle_interrupt()

        self.report()

    # ---------- REPORT ----------
    def report(self):
        print("\n--- Execution Finished ---")
        print("Registers:", self.regs)
        print("Clock Cycles:", self.cycles)
        print("Instructions Executed:", self.instructions)
        print("CPI:", round(self.cycles / max(1, self.instructions), 2))
        print("Cache Hits:", self.cache.hits)
        print("Cache Misses:", self.cache.misses)
        total = self.cache.hits + self.cache.misses
        if total > 0:
            print("Cache Hit Ratio:", round(self.cache.hits / total, 2))

# ---------------- MAIN ----------------
def load_program(filename):
    with open(filename) as f:
        return [line.strip() for line in f if line.strip()]

if __name__ == "__main__":
    print("CPU simulator started")
    program = load_program("instructions.txt")
    cpu = CPU()
    cpu.run(program)
