"""Minimal line protocol for testing transports that implement a_send()."""
from Config import cfgget


class Shell:
    MICROS_VERSION = '0.0.0'

    def __init__(self):
        self.locked = cfgget('auth')
        self.configuring = False

    def prompt(self):
        prefix = '[password] ' if self.locked else '[configure] ' if self.configuring else ''
        return prefix + cfgget('devfid') + ' $ '

    async def shell(self, command):
        command = command.strip()
        if command == 'hello':
            await self.a_send(f"hello:{cfgget('devfid')}:{cfgget('hwuid')}:dev")
        elif command and self.locked:
            if command != cfgget('appwd'):
                await self.a_send('AuthFailed\nBye!')
                await self.a_send(self.prompt())
                return False
            self.locked = False
            await self.a_send('AuthOk')
        elif command in ('conf', 'noconf'):
            self.configuring = command == 'conf'
        elif self.configuring and command == 'devfid':
            await self.a_send(cfgget('devfid'))
        elif command == 'version':
            await self.a_send(self.MICROS_VERSION)
        elif command == 'help':
            await self.a_send('[MICROS]')
            await self.a_send('Available commands: hello, version, help')
        elif command:
            raise AssertionError(f'Unsupported mock shell command: {command!r}')
        await self.a_send(self.prompt())
        return True
