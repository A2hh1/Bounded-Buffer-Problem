import threading
import time
import random

# 👤 Get user input
BUFFER_SIZE = int(input("Enter buffer size: "))
NUM_PRODUCERS = int(input("Enter number of producers: "))
NUM_CONSUMERS = int(input("Enter number of consumers: "))
ITEMS_PER_PRODUCER = int(input("Enter number of items each producer will produce: "))

# Shared buffer and synchronization tools
buffer = []
empty_slots = threading.Semaphore(BUFFER_SIZE)
full_slots = threading.Semaphore(0)
buffer_lock = threading.Lock()

# Producer function
def producer(producer_id):
    for i in range(ITEMS_PER_PRODUCER):
        item = f"Item-{producer_id}-{i}"
        empty_slots.acquire()  # Wait for empty slot
        with buffer_lock:
            buffer.append(item)
            print(f"Producer {producer_id} produced: {item}")
        full_slots.release()   # Signal item is available
        time.sleep(random.uniform(0.1, 0.4))  # Simulate time

# Consumer function
def consumer(consumer_id, total_items):
    for _ in range(total_items):
        full_slots.acquire()  # Wait for available item
        with buffer_lock:
            item = buffer.pop(0)
            print(f"Consumer {consumer_id} consumed: {item}")
        empty_slots.release()  # Signal slot is free
        time.sleep(random.uniform(0.2, 0.5))

# Create and start threads
producer_threads = [
    threading.Thread(target=producer, args=(i,))
    for i in range(NUM_PRODUCERS)
]

# Each consumer should consume a fair share of total items
TOTAL_ITEMS = NUM_PRODUCERS * ITEMS_PER_PRODUCER
ITEMS_PER_CONSUMER = TOTAL_ITEMS // NUM_CONSUMERS
EXTRA = TOTAL_ITEMS % NUM_CONSUMERS

consumer_threads = []
for i in range(NUM_CONSUMERS):
    # Distribute leftover items fairly
    items_to_consume = ITEMS_PER_CONSUMER + (1 if i < EXTRA else 0)
    t = threading.Thread(target=consumer, args=(i, items_to_consume))
    consumer_threads.append(t)

# Start all threads
for t in producer_threads + consumer_threads:
    t.start()

# Wait for all to finish
for t in producer_threads + consumer_threads:
    t.join()

print("\n✅ All producers and consumers have finished.")
