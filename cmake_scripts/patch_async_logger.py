#!/usr/bin/env python3
"""Patch AsyncLogger shared_queue.hpp to remove condition_variable dependency.

mingw-w64 win32 threads lacks std::condition_variable support (__gthread_cond_t
undefined), so replace blocking condition_variable wait with a spin-wait + yield
loop, and remove the condition_variable member / notify call.
"""
import re
import sys

content = open(sys.argv[1], encoding="utf-8").read()

# 1. Remove condition_variable include
content = content.replace("#include <condition_variable>\n", "")

# 2. Remove data_cond_.notify_one() from push
content = content.replace("""            data_cond_.notify_one();
""", "")

# 3. Replace wait_and_pop body: spin-wait + yield instead of condition_variable.wait
old_wait = """        void wait_and_pop(T& popped_item)
        {
            std::unique_lock<std::mutex> lock(m_);
            while (queue_.empty()) {
                data_cond_.wait(lock);
                //  This 'while' loop is equal to
                //  data_cond_.wait(lock, [](bool result){return !queue_.empty();});
            }
            popped_item = std::move(queue_.front());
            queue_.pop();
        }"""
new_wait = """        void wait_and_pop(T& popped_item)
        {
            std::unique_lock<std::mutex> lock(m_);
            while (queue_.empty()) {
                lock.unlock();
                std::this_thread::yield();
                lock.lock();
            }
            popped_item = std::move(queue_.front());
            queue_.pop();
        }"""

if old_wait not in content:
    print("ERROR: wait_and_pop pattern did not match", file=sys.stderr)
    sys.exit(1)
content = content.replace(old_wait, new_wait)

# 4. Remove condition_variable member declaration
content = content.replace("""        std::condition_variable data_cond_;

""", "")

open(sys.argv[1], "w", encoding="utf-8").write(content)
print("Patched shared_queue.hpp: removed condition_variable dependency")
