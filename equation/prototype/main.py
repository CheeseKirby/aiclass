"""Backward-compatible Equation entry point.

Implementation lives in focused modules; these aliases preserve the v1 import surface.
"""

from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from prototype import agent, agent_logging, cli, config, context, tools

AGENT_NAME = config.AGENT_NAME
COMMAND_TIMEOUT_SECONDS = config.COMMAND_TIMEOUT_SECONDS
CONFIG_KEYS = config.CONFIG_KEYS
CONTEXT_MAX_CHARS = config.CONTEXT_MAX_CHARS
CONTEXT_RESULT_PREVIEW_CHARS = config.CONTEXT_RESULT_PREVIEW_CHARS
CONTEXT_SUMMARY_MAX_CHARS = config.CONTEXT_SUMMARY_MAX_CHARS
ENV_FILE = config.ENV_FILE
IGNORED_DIRS = config.IGNORED_DIRS
LLM_MAX_ATTEMPTS = config.LLM_MAX_ATTEMPTS
LLM_RETRY_BASE_DELAY_SECONDS = config.LLM_RETRY_BASE_DELAY_SECONDS
MAX_FILE_BYTES = config.MAX_FILE_BYTES
MAX_SEARCH_RESULTS = config.MAX_SEARCH_RESULTS
PROJECT_ROOT = config.PROJECT_ROOT
SENSITIVE_FILE_NAMES = config.SENSITIVE_FILE_NAMES
SYSTEM_INSTRUCTIONS = config.SYSTEM_INSTRUCTIONS
UNSAFE_COMMAND_TOKENS = config.UNSAFE_COMMAND_TOKENS
clean_env_value = config.clean_env_value
config_status = config.config_status
load_openai_client = config.load_openai_client
load_project_env = config.load_project_env
safe_error_text = config.safe_error_text
TOOL_SCHEMAS = tools.TOOL_SCHEMAS
build_tool_history = tools.build_tool_history
build_tool_result = tools.build_tool_result
dispatch_tool = tools.dispatch_tool
is_allowed_command = tools.is_allowed_command
is_sensitive_file = tools.is_sensitive_file
iter_project_files = tools.iter_project_files
list_files = tools.list_files
parse_tool_call_arguments = tools.parse_tool_call_arguments
read_file = tools.read_file
replace_text = tools.replace_text
resolve_project_path = tools.resolve_project_path
run_command = tools.run_command
run_tool_call = tools.run_tool_call
search_text = tools.search_text
split_command = tools.split_command
to_chat_tools = tools.to_chat_tools
write_file = tools.write_file
agent_log_path = agent_logging.agent_log_path
classify_failure = agent_logging.classify_failure
log_agent_event = agent_logging.log_agent_event
preview_text = agent_logging.preview_text
sanitize_tool_arguments = agent_logging.sanitize_tool_arguments
tool_result_status = agent_logging.tool_result_status
build_context_summary = context.build_context_summary
compact_agent_messages = context.compact_agent_messages
group_agent_rounds = context.group_agent_rounds
messages_char_count = context.messages_char_count
add_tool_call = agent.add_tool_call
ask_gpt = agent.ask_gpt
ask_gpt_with_tools = agent.ask_gpt_with_tools
ask_gpt_with_tools_trace = agent.ask_gpt_with_tools_trace
build_mini_agent_final_answer = agent.build_mini_agent_final_answer
build_offline_agent_history = agent.build_offline_agent_history
build_offline_final_answer = agent.build_offline_final_answer
build_trace_max_steps_summary = agent.build_trace_max_steps_summary
call_with_retry = agent.call_with_retry
choose_mini_agent_tool_calls = agent.choose_mini_agent_tool_calls
describe_tool_call = agent.describe_tool_call
run_agent_chat = agent.run_agent_chat
run_agent_chat_trace = agent.run_agent_chat_trace
run_mini_agent = agent.run_mini_agent
to_chat_messages = agent.to_chat_messages
parse_tool_arguments = cli.parse_tool_arguments
print_api_error = cli.print_api_error
run_offline_agent_file = cli.run_offline_agent_file
run_tool_call_file = cli.run_tool_call_file
run_tool_history_file = cli.run_tool_history_file
run_tool_result_file = cli.run_tool_result_file
show_tool_schemas = cli.show_tool_schemas

main = cli.main

if __name__ == "__main__":
    main()
