# E2 命令与输出节选

2026-12-16，北京时间。仓库根目录下使用 records/capture.py 分别采集每次运行。以下省略命令中的本机路径、导入堆栈及空输出。首个失败来自测试模块导入，未执行断言。后续增加检查实现及异常用例，保留原测试。

## initial

22:06:35 开始，采集耗时 1.026 秒，退出码 1。

```text
python -B -m unittest discover -s tests/security -v
ModuleNotFoundError: No module named 'check_evidence'
FAILED (errors=1)
```

## checks

22:06:37 开始，采集耗时 123.523 秒，退出码 0。

```text
python -B -m unittest discover -s tests/security -v
test_ignored_local_files_and_uncommitted_changes (test_check_evidence.ReviewTests.test_ignored_local_files_and_uncommitted_changes) ... ok
test_location_without_content (test_check_evidence.ReviewTests.test_location_without_content) ... ok
test_missing_ignore_rule (test_check_evidence.ReviewTests.test_missing_ignore_rule) ... ok
test_placeholder_and_dynamic_reference (test_check_evidence.ReviewTests.test_placeholder_and_dynamic_reference) ... ok
test_sensitive_shapes (test_check_evidence.ReviewTests.test_sensitive_shapes) ... ok
test_tracked_private_file_even_if_empty (test_check_evidence.ReviewTests.test_tracked_private_file_even_if_empty) ... ok
test_unreadable_export_requires_review (test_check_evidence.ReviewTests.test_unreadable_export_requires_review) ... ok
test_empty_export (test_export_failures.FailureTests.test_empty_export) ... ok
test_incomplete_manifest (test_export_failures.FailureTests.test_incomplete_manifest) ... ok
test_missing_export (test_export_failures.FailureTests.test_missing_export) ... ok
test_nonzero_preserves_output (test_export_failures.FailureTests.test_nonzero_preserves_output) ... ok
test_timeout_preserves_flushed_output (test_export_failures.FailureTests.test_timeout_preserves_flushed_output) ... ok
test_unredacted_example_is_flagged_after_capture (test_export_failures.FailureTests.test_unredacted_example_is_flagged_after_capture) ... ok

----------------------------------------------------------------------
Ran 13 tests in 120.294s

OK
```

## sec02

22:08:41 开始，采集耗时 8.283 秒，退出码 1。

```text
python -B tests/security/check_evidence.py
snapshot 7f7aeaa8d511acfe3ab29e8a9af65a2a71328405
working tree exclusions 6/6
deploy/prepare.py:14 assignment
deploy/prepare.py:15 assignment
deploy/prepare.py:16 assignment
deploy/tests/test_prepare.py:37 url-credential
checked_text=96 review_items=4
```

## regression

22:08:52 开始，采集耗时 1.955 秒，退出码 0。

```text
python -B -m unittest discover -s records/tests -v
test_existing_run_cannot_be_overwritten (test_capture.CaptureTests.test_existing_run_cannot_be_overwritten) ... ok
test_launch_error_records_reason (test_capture.CaptureTests.test_launch_error_records_reason) ... ok
test_nonzero_exit_retains_both_streams (test_capture.CaptureTests.test_nonzero_exit_retains_both_streams) ... ok
test_timeout_preserves_partial_output (test_capture.CaptureTests.test_timeout_preserves_partial_output) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.897s

OK
```

## 补充核对 #22

此前在 #22 的检出目录中直接运行同一脚本，进程退出码 1，以下为独立保存的标准输出。

```text
python -B <检查目录>/check_evidence.py
snapshot 6f34ce62bab881f1b0b6aea9f84476b37b43d831
working tree exclusions 6/6
deploy/prepare.py:14 assignment
deploy/prepare.py:15 assignment
deploy/prepare.py:16 assignment
deploy/tests/test_prepare.py:37 url-credential
checked_text=99 review_items=4
```
