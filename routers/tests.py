import asyncio
import subprocess

from fastapi import APIRouter

import helper
import settings

tests_router = APIRouter()


@tests_router.get("/run_test/{test_id}")
async def run_test(test_id: str):
    """API 來觸發 pytest 測試"""

    def sync_run(args):

        return subprocess.run(args)

    if test_id in settings.RUNNING_TASKS:
        return {"message": "測試正在進行中"}

    exit_code = None
    stdout = None
    stderr = None
    output = {"exit_code": exit_code, "stdout": stdout, "stderr": stderr}

    try:
        test_platform, test_info = helper.get_test(test_id)
        loop = asyncio.get_running_loop()
        settings.RUNNING_TASKS.append(test_id)
        process_result = await loop.run_in_executor(
            None,
            sync_run,
            [
                "pytest",
                "-vs",
                f"test_cases/{test_platform}/{test_info[0]}::{test_info[1]}::{test_info[2]}",
            ],
        )
        settings.RUNNING_TASKS.remove(test_id)

        output.update(
            {
                "test_info": test_id,
                "exit_code": process_result.returncode,
            }
        )

    except Exception as e:
        output["error"] = str(e)

    return output


@tests_router.get("/test_status/{test_id}")
async def task_status(test_id: str):
    """查詢測試狀態"""
    if test_id in settings.RUNNING_TASKS:
        status = "測試中"
    else:
        status = "非測試中"

    return {"test_id": test_id, "status": status}
