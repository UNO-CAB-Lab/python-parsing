# Start Here: Your Study Data

This guide is intended to accompany a lab-provided study folder. The folder typically contains `Survey.xlsx`, `Survey.csv`, the `sensorData` directory, and `Analysis.ipynb`. It may also contain AI skills in a hidden `.agents` directory.

## Open the Notebook

1. Open the study folder in Visual Studio Code.
2. Install CBACABLab in your Python environment:
   ```bash
   python -m pip install CBACABLab
   ```
3. Open `Analysis.ipynb` and select the notebook kernel for that same environment. The notebook's SurvivalScale example requires the separate `SurvivalScale` package.
4. Review the notebook cells before running them in order. Check that `STUDY_DIR` points to your study folder and update example question names and settings for your study. Some cells rebuild sensor data in the database; check their settings before running them.
5. Review the mapping, intermediate checks, and outputs before interpreting the results. Do not assume the example models are appropriate for your research question. MCP is optional and is not needed to use the notebook.

If you use your own data rather than a lab-provided study, confirm that your survey exports and iMotions files have the expected formats and adjust the paths and settings accordingly.

## Preparing a New Study

For a **CBA CAB Lab study**, provide your lab collaborator access to the Qualtrics survey before data collection. CBA CAB Lab staff will add the required embedded data fields and question-marker JavaScript.

For **other labs** setting up their own studies, add `iMotionsStudy` and `iMotionsRespondent` as embedded data fields and add the supplied question-marker JavaScript to every survey question before collecting data. Verify that the identifiers and start/end markers are recorded correctly in an end-to-end test. See [Preparing a Qualtrics Study for iMotions](https://github.com/UNO-CAB-Lab/python-parsing#preparing-a-qualtrics-study-for-imotions) for the script, setup details, and test checklist.

## Using AI Assistance

CBACABLab skills can help a compatible assistant explain analysis decisions and flag potential problems, but they do not install CBACABLab or guarantee correct results. Installing the Python package does not automatically install the skills.

Open the study folder as your workspace and check whether your client has discovered the skills. In VS Code, use **Chat: Open Customizations** and inspect **Skills**. Supported skill locations vary by client and harness; see the [VS Code skill-location reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference). A `.agents` folder is not necessarily discovered by every client.

After confirming that the skills are available, you could ask:

> Use the CBACABLab skills to help me understand my study data. Explain important choices and ask me when information is missing.

Review the assistant's suggestions and consult a qualified methods expert when needed.

## Privacy

CBACABLab and its MCP server process files locally, but an AI client may send prompts, selected file contents, tool results, or notebook output to its model provider. Before using an assistant with study data, review your client's settings, institutional policies, and participant-consent requirements. Do not share sensitive data unless authorized.

## Delivery Versions

The lab preparing the study folder should fill in this record for each delivery. Use a source revision when a component has no version; mark unknown values as unknown rather than guessing.

- Notebook version or source revision: not recorded
- Skills version or source revision: not recorded
- Recommended CBACABLab version: not recorded

You can check the CBACABLab version installed in the selected notebook kernel by running:

```python
from importlib.metadata import version

print(version("CBACABLab"))
```

For installation details, package methods, and optional MCP setup, see the [CBACABLab README](https://github.com/UNO-CAB-Lab/python-parsing#readme).
