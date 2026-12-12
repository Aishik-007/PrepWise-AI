## 0 -- Very Low
## 1 -- Medium
## 2 -- Very Good

answer_evaluation_data=[
    {
        "query": "What is interrupt-driven I/O?",
        "answer": """Interrupt-driven I/O is a method where the processor issues an I/O command on behalf of a process. If the instruction is non-blocking, the processor continues executing the process. If it is blocking, the OS blocks the current process and schedules another process.""",
        "correctness": 2,
        "relevance": 2,
        "faithfulness": 2
    },{
        "query":"What is Caching?",
        "answer":"Caching is defined as copying information into a faster storage system (such as using high-speed memory to hold recently-accessed data). Access to the cached copy is more efficient than access to the original, and it is used to improve I/O efficiency for files that are shared by applications or written and reread rapidly. Unlike a buffer, a cache holds a copy on faster storage of an item that resides elsewhere.",
        "correctness":2,
        "relevance":2,
        "faithfulness":2
    },{
        "query":"What is Thread?",
        "answer":"A thread, sometimes called a lightweight process (LWP), is a basic unit of CPU utilization. It comprises a thread ID, a program counter, a register set, and a stack.",
        "correctness":2,
        "relevance":2,
        "faithfulness":2
    },{
        "query":"State the no of ways we can apply buffering?",
        "answer":"Based on the provided documents, buffering is done for three reasons (or ways) To cope with a speed mismatch between the producer and consumer of a data stream (Source: sample.pdf, Page 90).To adapt between devices that have different data-transfer sizes (Source: sample.pdf, Page 92).To support copy semantics for application I/O (Source: sample.pdf, Page 92).",
        "correctness":2,
        "relevance":2,
        "faithfulness":2
    },{
        "query": "Who stated the necessary conditions for deadlock and state all four conditions?",
        "answer": "Based on the provided documents, Coffman (1971) identified the four conditions that must hold simultaneously for there to be a deadlock1. **Mutual Exclusion Condition:** The resources involved are non-shareable (at least one resource must be held in a non-shareable mode, where only one process at a time claims exclusive control).2. **Hold and Wait Condition:** A requesting process holds already allocated resources while waiting for additional resources that are currently being held by other processes.3. **No-Preemptive Condition:** Resources already allocated to a process cannot be preempted (cannot be removed from the process).4. **Circular Wait Condition:** (Implied by the context discussing the dynamic examination to ensure a circular wait condition can never exist, though the explicit four-condition list in the text includes Mutual Exclusion, Hold and Wait, and No-Preemptive, with the fourth being referenced as part of Coffman's conditions).",
        "correctness": 1,
        "relevance": 2,
        "faithfulness": 1
    },{
        "query":"How does the basic interrupt mechanism work?",
        "answer":"The CPU senses an interrupt-request line after executing every instruction. A device controller raises an interrupt by asserting a signal. The CPU saves its state and transfers control to the interrupt handler. The handler identifies and services the interrupt, then returns control to the interrupted program.",
        "correctness":2,
        "relevance":2,
        "faithfulness":2

    },{
        "query": "How does demand paging work?",
        "answer": """Processes reside on secondary memory, and only required pages are brought into memory using a lazy swapper. A page is loaded only when needed. Pure demand paging loads pages into memory only when they are required.""",
        "correctness": 2,
        "relevance": 2,
        "faithfulness": 2
    },{
        "query": "What happens when a TLB hit or a TLB miss occurs?",
        "answer": """On a TLB hit, the frame number is found in the TLB and used to access memory, requiring one memory access. On a TLB miss, the page table is accessed to obtain the frame number, followed by the memory access. The mapping is then stored in the TLB for future use.""",
        "correctness": 2,
        "relevance": 2,
        "faithfulness": 2
    }
]

def calculate_answer_score(example):
    metrics=["correctness", "relevance", "faithfulness"]

    for metric in metrics:
        if example[metric] not in (0, 1, 2):
            raise ValueError(f"Invalid score for {metric}")

    total_score = sum(example[metric] for metric in metrics)
    return total_score

def evaluate_answer_dataset(evaluation_data):
    if not evaluation_data:
        raise ValueError("Evaluation dataset cannot be empty!")

    total_score=0

    for example in evaluation_data:
        total_score+=calculate_answer_score(example)

    average_score=total_score/len(evaluation_data)
    return average_score
