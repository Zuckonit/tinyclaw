"""Secure shell execution with configurable security"""

import sh
from typing import Optional
from pathlib import Path
from .config import Config


class SecureShell:
    """Secure shell command executor with configurable whitelist/blacklist"""
    
    def __init__(self, config: Config):
        self.config = config
        self.security = config.security
    
    def _extract_base_command(self, command: str) -> str:
        """Extract base command from command string"""
        parts = command.strip().split()
        return parts[0] if parts else ""
    
    def _check_approval_required(self, command: str) -> tuple[bool, str]:
        """Check if command requires approval"""
        command_lower = command.lower()
        
        for pattern in self.security.require_approval:
            if pattern.lower() in command_lower:
                return True, f"命令 '{command}' 需要用户审批 (匹配模式：{pattern})"
        
        return False, ""
    
    def _check_command(self, command: str) -> tuple[bool, str]:
        """
        Check if command is allowed
        
        Returns:
            (allowed, message)
        """
        # Check if security is enabled
        if not self.security.enabled:
            return True, "安全检查已禁用"
        
        # Extract base command
        base_cmd = self._extract_base_command(command)
        if not base_cmd:
            return False, "空命令"
        
        # Check approval required
        needs_approval, approval_msg = self._check_approval_required(command)
        if needs_approval:
            return False, approval_msg
        
        # Check blacklist (highest priority)
        if base_cmd in self.security.blocklist:
            return False, f"命令 '{base_cmd}' 在黑名单中，禁止执行"
        
        # Check mode-specific rules
        if self.security.mode == "deny":
            return False, "当前模式禁止所有命令执行"
        
        elif self.security.mode == "allowlist":
            if base_cmd not in self.security.allowlist:
                return False, f"命令 '{base_cmd}' 不在白名单中"
        
        elif self.security.mode == "blocklist":
            # Already checked blacklist above
            pass
        
        elif self.security.mode == "full":
            # Full mode - allow everything (dangerous!)
            pass
        
        else:
            return False, f"未知的安全模式：{self.security.mode}"
        
        return True, "允许执行"
    
    def execute(
        self,
        command: str,
        timeout: Optional[int] = None,
        cwd: Optional[str] = None,
    ) -> str:
        """
        Execute shell command securely
        """
        # Security check
        allowed, message = self._check_command(command)
        if not allowed:
            raise PermissionError(message)
        
        # Get timeout
        exec_timeout = timeout or self.security.timeout
        
        # Extract command and arguments
        parts = command.strip().split()
        base_cmd = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        try:
            # Execute command
            cmd = sh.Command(base_cmd)
            result = cmd(
                *args,
                _timeout=exec_timeout,
                _err_to_out=True,
                _cwd=cwd,
            )
            
            # Handle output
            if hasattr(result, 'stdout'):
                output = result.stdout
            else:
                output = str(result)
            
            # Check output size
            max_size = self.security.max_output_size
            if len(output) > max_size:
                output = output[:max_size] + f"\n... [输出被截断，超过 {max_size} 字节]"
            
            return output
            
        except sh.ErrorReturnCode as e:
            stderr = e.stderr.decode("utf-8", errors="replace") if e.stderr else str(e)
            raise RuntimeError(f"执行失败：{stderr}")
        
        except sh.TimeoutException:
            raise TimeoutError(f"命令执行超时 ({exec_timeout}秒)")
        
        except Exception as e:
            raise RuntimeError(f"执行异常：{type(e).__name__}: {e}")
    
    def is_allowed(self, command: str) -> tuple[bool, str]:
        """Check if command is allowed without executing"""
        return self._check_command(command)
    
    def get_allowed_commands(self) -> set:
        """Get set of allowed commands"""
        if self.security.mode == "deny":
            return set()
        elif self.security.mode == "allowlist":
            return self.security.allowlist - self.security.blocklist
        elif self.security.mode == "blocklist":
            return self.security.allowlist - self.security.blocklist
        else:  # full mode
            return self.security.allowlist
    
    def get_forbidden_commands(self) -> set:
        """Get set of forbidden commands"""
        return self.security.blocklist | set(self.security.require_approval)
