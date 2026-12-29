"""start.py log command... : runs a long job apart from the chat, so closing the chat does not stop it"""
import subprocess, sys
print('started', subprocess.Popen(['caffeinate', '-i', *sys.argv[2:]], stdout=open(sys.argv[1], 'a'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True).pid)
