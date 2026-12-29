(event `self.ReceiveTick` (params (DeltaSeconds))
  (bind _pc (`GameplayStatics.GetPlayerController` 0))
  (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) (select `bool` (`PlayerController.IsInputKeyDown` _pc "LeftShift") :`true` 520.0 :`false` 200.0))
  (`Pawn.AddMovementInput` (`Actor.GetActorForwardVector`) (- (`PlayerController.GetInputAnalogKeyState` _pc "W") (`PlayerController.GetInputAnalogKeyState` _pc "S")))
  (`Pawn.AddMovementInput` (`Actor.GetActorRightVector`) (- (`PlayerController.GetInputAnalogKeyState` _pc "D") (`PlayerController.GetInputAnalogKeyState` _pc "A")))
  (bind (_dx _dy) (`PlayerController.GetInputMouseDelta` _pc))
  (`Pawn.AddControllerYawInput` (* _dx 1.0))
  (`Pawn.AddControllerPitchInput` (* _dy -1.0)))

(event `Key|SpaceBar`
  (params (Key))
  (:`Pressed` (`Character.Jump`))
  (:`Released` (`Character.StopJumping`)))

(event `Key|F`
  (params (Key))
  (:`Pressed` (`KismetSystemLibrary.ExecuteConsoleCommand` "stat unit")))
