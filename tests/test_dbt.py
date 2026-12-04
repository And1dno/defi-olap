import os
import subprocess


def test_dbt_models():
    dbt_dir = os.path.join(os.path.dirname(__file__), "..", "dbt_project")
    result = subprocess.run(
        ["dbt", "test", "--profiles-dir", "."],
        cwd=dbt_dir,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"dbt test failed:\n{result.stdout}\n{result.stderr}"
