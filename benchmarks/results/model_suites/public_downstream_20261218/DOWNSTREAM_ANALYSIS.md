# Public-data downstream consequence experiment

Tasks: 40. Data source: OPV-DB v2.0.0 (https://doi.org/10.5281/zenodo.23951239, CC BY 4.0).

The target molecule has a published PCE record. A valid but wrong submission either retrieves another molecule's record or retrieves no record. `correct_record` is algebraically coupled to exact edit success; the downstream consequence is the error split and the magnitude of wrong PCE values.

## Overall

| model | arm | exact | correct record | wrong record | no record | rejected/failed/invalid | wasted queries |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | MolHands, persistent IDs | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Checked SMILES | 27/40 | 27/40 (67.5%) | 0 (0.0%) | 2 (5.0%) | 11 | 13 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | 31/40 | 31/40 (77.5%) | 0 (0.0%) | 6 (15.0%) | 3 | 9 |
| `DeepSeek-V4.1-Flash` | RDKit code | 38/40 | 38/40 (95.0%) | 0 (0.0%) | 2 (5.0%) | 0 | 2 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | 37/40 | 37/40 (92.5%) | 0 (0.0%) | 3 (7.5%) | 0 | 3 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `GLM-4-FlashX` | MolHands, persistent IDs | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `GLM-4-FlashX` | Checked SMILES | 9/40 | 9/40 (22.5%) | 0 (0.0%) | 2 (5.0%) | 29 | 31 |
| `GLM-4-FlashX` | Free-form SMILES | 10/40 | 10/40 (25.0%) | 0 (0.0%) | 29 (72.5%) | 1 | 30 |
| `GLM-4-FlashX` | RDKit code | 0/40 | 0/40 (0.0%) | 0 (0.0%) | 0 (0.0%) | 40 | 40 |
| `GLM-4-FlashX` | Generic RDKit MCP | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `GLM-4-FlashX` | MolHands, short labels | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, persistent IDs | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `Qwen3.8-Flash` | Checked SMILES | 28/40 | 28/40 (70.0%) | 0 (0.0%) | 7 (17.5%) | 5 | 12 |
| `Qwen3.8-Flash` | Free-form SMILES | 26/40 | 26/40 (65.0%) | 0 (0.0%) | 13 (32.5%) | 1 | 14 |
| `Qwen3.8-Flash` | RDKit code | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `Qwen3.8-Flash` | Generic RDKit MCP | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, short labels | 40/40 | 40/40 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 | 0 |

## Paired downstream consequences

Positive differences favor MolHands in retrieving the intended experimental record. Intervals resample parent structures.

| model | comparison | joined | difference | 95% CI | discordant downstream outcomes |
| --- | --- | ---: | ---: | ---: | --- |
| `DeepSeek-V4.1-Flash` | Checked SMILES | 40 | +32.5% | +17.5%--+47.5% | molhands_correct_arm_no_record=2, molhands_correct_arm_rejected=11 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | 40 | +22.5% | +10.0%--+35.0% | molhands_correct_arm_no_record=6, molhands_correct_arm_rejected=3 |
| `DeepSeek-V4.1-Flash` | RDKit code | 40 | +5.0% | +0.0%--+12.5% | molhands_correct_arm_no_record=2 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | 40 | +7.5% | +0.0%--+17.5% | molhands_correct_arm_no_record=3 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | 40 | +0.0% | +0.0%--+0.0% | none |
| `GLM-4-FlashX` | Checked SMILES | 40 | +77.5% | +65.0%--+90.0% | molhands_correct_arm_no_record=2, molhands_correct_arm_rejected=29 |
| `GLM-4-FlashX` | Free-form SMILES | 40 | +75.0% | +62.5%--+87.5% | molhands_correct_arm_invalid_structure=1, molhands_correct_arm_no_record=29 |
| `GLM-4-FlashX` | RDKit code | 40 | +100.0% | +100.0%--+100.0% | molhands_correct_arm_rejected=40 |
| `GLM-4-FlashX` | Generic RDKit MCP | 40 | +0.0% | +0.0%--+0.0% | none |
| `GLM-4-FlashX` | MolHands, short labels | 40 | +0.0% | +0.0%--+0.0% | none |
| `Qwen3.8-Flash` | Checked SMILES | 40 | +30.0% | +17.5%--+45.0% | molhands_correct_arm_no_record=7, molhands_correct_arm_rejected=5 |
| `Qwen3.8-Flash` | Free-form SMILES | 40 | +35.0% | +20.0%--+50.0% | molhands_correct_arm_invalid_structure=1, molhands_correct_arm_no_record=13 |
| `Qwen3.8-Flash` | RDKit code | 40 | +0.0% | +0.0%--+0.0% | none |
| `Qwen3.8-Flash` | Generic RDKit MCP | 40 | +0.0% | +0.0%--+0.0% | none |
| `Qwen3.8-Flash` | MolHands, short labels | 40 | +0.0% | +0.0%--+0.0% | none |

## By edit class

| model | arm | edit class | evaluations | correct record | wrong record | no record |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `DeepSeek-V4.1-Flash` | MolHands, persistent IDs | `cl_to_br` | 5 | 5 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, persistent IDs | `cl_to_f` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, persistent IDs | `f_to_cl` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, persistent IDs | `o_to_s` | 11 | 11 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, persistent IDs | `s_to_o` | 6 | 6 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Checked SMILES | `cl_to_br` | 5 | 5 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Checked SMILES | `cl_to_f` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Checked SMILES | `f_to_cl` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Checked SMILES | `o_to_s` | 11 | 4 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Checked SMILES | `s_to_o` | 6 | 0 | 0 | 2 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | `cl_to_br` | 5 | 5 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | `cl_to_f` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | `f_to_cl` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | `o_to_s` | 11 | 6 | 0 | 2 |
| `DeepSeek-V4.1-Flash` | Free-form SMILES | `s_to_o` | 6 | 2 | 0 | 4 |
| `DeepSeek-V4.1-Flash` | RDKit code | `cl_to_br` | 5 | 5 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | RDKit code | `cl_to_f` | 9 | 8 | 0 | 1 |
| `DeepSeek-V4.1-Flash` | RDKit code | `f_to_cl` | 9 | 8 | 0 | 1 |
| `DeepSeek-V4.1-Flash` | RDKit code | `o_to_s` | 11 | 11 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | RDKit code | `s_to_o` | 6 | 6 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | `cl_to_br` | 5 | 4 | 0 | 1 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | `cl_to_f` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | `f_to_cl` | 9 | 8 | 0 | 1 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | `o_to_s` | 11 | 11 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | Generic RDKit MCP | `s_to_o` | 6 | 5 | 0 | 1 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | `cl_to_br` | 5 | 5 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | `cl_to_f` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | `f_to_cl` | 9 | 9 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | `o_to_s` | 11 | 11 | 0 | 0 |
| `DeepSeek-V4.1-Flash` | MolHands, short labels | `s_to_o` | 6 | 6 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, persistent IDs | `cl_to_br` | 5 | 5 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, persistent IDs | `cl_to_f` | 9 | 9 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, persistent IDs | `f_to_cl` | 9 | 9 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, persistent IDs | `o_to_s` | 11 | 11 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, persistent IDs | `s_to_o` | 6 | 6 | 0 | 0 |
| `GLM-4-FlashX` | Checked SMILES | `cl_to_br` | 5 | 3 | 0 | 0 |
| `GLM-4-FlashX` | Checked SMILES | `cl_to_f` | 9 | 6 | 0 | 0 |
| `GLM-4-FlashX` | Checked SMILES | `f_to_cl` | 9 | 0 | 0 | 1 |
| `GLM-4-FlashX` | Checked SMILES | `o_to_s` | 11 | 0 | 0 | 1 |
| `GLM-4-FlashX` | Checked SMILES | `s_to_o` | 6 | 0 | 0 | 0 |
| `GLM-4-FlashX` | Free-form SMILES | `cl_to_br` | 5 | 3 | 0 | 2 |
| `GLM-4-FlashX` | Free-form SMILES | `cl_to_f` | 9 | 7 | 0 | 2 |
| `GLM-4-FlashX` | Free-form SMILES | `f_to_cl` | 9 | 0 | 0 | 9 |
| `GLM-4-FlashX` | Free-form SMILES | `o_to_s` | 11 | 0 | 0 | 11 |
| `GLM-4-FlashX` | Free-form SMILES | `s_to_o` | 6 | 0 | 0 | 5 |
| `GLM-4-FlashX` | RDKit code | `cl_to_br` | 5 | 0 | 0 | 0 |
| `GLM-4-FlashX` | RDKit code | `cl_to_f` | 9 | 0 | 0 | 0 |
| `GLM-4-FlashX` | RDKit code | `f_to_cl` | 9 | 0 | 0 | 0 |
| `GLM-4-FlashX` | RDKit code | `o_to_s` | 11 | 0 | 0 | 0 |
| `GLM-4-FlashX` | RDKit code | `s_to_o` | 6 | 0 | 0 | 0 |
| `GLM-4-FlashX` | Generic RDKit MCP | `cl_to_br` | 5 | 5 | 0 | 0 |
| `GLM-4-FlashX` | Generic RDKit MCP | `cl_to_f` | 9 | 9 | 0 | 0 |
| `GLM-4-FlashX` | Generic RDKit MCP | `f_to_cl` | 9 | 9 | 0 | 0 |
| `GLM-4-FlashX` | Generic RDKit MCP | `o_to_s` | 11 | 11 | 0 | 0 |
| `GLM-4-FlashX` | Generic RDKit MCP | `s_to_o` | 6 | 6 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, short labels | `cl_to_br` | 5 | 5 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, short labels | `cl_to_f` | 9 | 9 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, short labels | `f_to_cl` | 9 | 9 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, short labels | `o_to_s` | 11 | 11 | 0 | 0 |
| `GLM-4-FlashX` | MolHands, short labels | `s_to_o` | 6 | 6 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, persistent IDs | `cl_to_br` | 5 | 5 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, persistent IDs | `cl_to_f` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, persistent IDs | `f_to_cl` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, persistent IDs | `o_to_s` | 11 | 11 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, persistent IDs | `s_to_o` | 6 | 6 | 0 | 0 |
| `Qwen3.8-Flash` | Checked SMILES | `cl_to_br` | 5 | 5 | 0 | 0 |
| `Qwen3.8-Flash` | Checked SMILES | `cl_to_f` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | Checked SMILES | `f_to_cl` | 9 | 7 | 0 | 2 |
| `Qwen3.8-Flash` | Checked SMILES | `o_to_s` | 11 | 6 | 0 | 0 |
| `Qwen3.8-Flash` | Checked SMILES | `s_to_o` | 6 | 1 | 0 | 5 |
| `Qwen3.8-Flash` | Free-form SMILES | `cl_to_br` | 5 | 4 | 0 | 1 |
| `Qwen3.8-Flash` | Free-form SMILES | `cl_to_f` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | Free-form SMILES | `f_to_cl` | 9 | 7 | 0 | 2 |
| `Qwen3.8-Flash` | Free-form SMILES | `o_to_s` | 11 | 5 | 0 | 5 |
| `Qwen3.8-Flash` | Free-form SMILES | `s_to_o` | 6 | 1 | 0 | 5 |
| `Qwen3.8-Flash` | RDKit code | `cl_to_br` | 5 | 5 | 0 | 0 |
| `Qwen3.8-Flash` | RDKit code | `cl_to_f` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | RDKit code | `f_to_cl` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | RDKit code | `o_to_s` | 11 | 11 | 0 | 0 |
| `Qwen3.8-Flash` | RDKit code | `s_to_o` | 6 | 6 | 0 | 0 |
| `Qwen3.8-Flash` | Generic RDKit MCP | `cl_to_br` | 5 | 5 | 0 | 0 |
| `Qwen3.8-Flash` | Generic RDKit MCP | `cl_to_f` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | Generic RDKit MCP | `f_to_cl` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | Generic RDKit MCP | `o_to_s` | 11 | 11 | 0 | 0 |
| `Qwen3.8-Flash` | Generic RDKit MCP | `s_to_o` | 6 | 6 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, short labels | `cl_to_br` | 5 | 5 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, short labels | `cl_to_f` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, short labels | `f_to_cl` | 9 | 9 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, short labels | `o_to_s` | 11 | 11 | 0 | 0 |
| `Qwen3.8-Flash` | MolHands, short labels | `s_to_o` | 6 | 6 | 0 | 0 |

## Wrong-record examples

| model | arm | task | target PCE | returned PCE | abs error |
| --- | --- | --- | ---: | ---: | ---: |
