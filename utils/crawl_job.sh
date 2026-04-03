#!/bin/bash

job51_process_name="job51_spider"
zl_process_name="zhilian_spider"
boss_process_name="boss_spider"
lp_process_name="liepin_spider"


job_pid=$(ps -ef | grep "$job51_process_name" | grep -v grep | awk '{print $2}')
zl_pid=$(ps -ef | grep "$zl_process_name" | grep -v grep | awk '{print $2}')
boss_pid=$(ps -ef | grep "$boss_process_name" | grep -v grep | awk '{print $2}')
lp_pid=$(ps -ef | grep "$lp_process_name" | grep -v grep | awk '{print $2}')

echo "JOB51 PID: $job_pid"
echo "ZL PID: $zl_pid"
echo "BOSS PID: $boss_pid"
echo "LP PID: $lp_pid"

# if [ -z "$job_pid" ]; then
#     echo "job51 进程不存在，执行命令"
#     nohup /home/invt/anaconda3/envs/pyjob/bin/python /home/invt/crawler/zpCrawl/spider/job51_spider.py  --system linux > /home/invt/crawler/zpCrawl/log/job51_log.log 2>&1 &
# else
#     echo "job51 进程已经存在，不执行任何操作"
# fi


if [ -z "$zl_pid" ]; then
    echo "zl 进程不存在，执行命令"
    nohup /home/invt/anaconda3/envs/pyjob/bin/python /home/invt/crawler/zpCrawl/spider/zhilian_spider.py  --system linux > /home/invt/crawler/zpCrawl/log/zhilian_log.log 2>&1 &
else
    echo "zl 进程已经存在，不执行任何操作"
fi


if [ -z "$boss_pid" ]; then
    echo "boss 进程不存在，执行命令"
    nohup /home/invt/anaconda3/envs/pyjob/bin/python /home/invt/crawler/zpCrawl/spider/boss_spider.py  --system linux > /home/invt/crawler/zpCrawl/log/boss_log.log 2>&1 &
else
    echo "boss 进程已经存在，不执行任何操作"
fi


if [ -z "$lp_pid" ]; then
    echo "lp 进程不存在，执行命令"
    nohup /home/invt/anaconda3/envs/pyjob/bin/python /home/invt/crawler/zpCrawl/spider/liepin_spider.py  --system linux > /home/invt/crawler/zpCrawl/log/liepin_log.log 2>&1 &
else
    echo "lp 进程已经存在，不执行任何操作"
fi