package lab.mixin;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.*;
import net.minecraft.world.level.gamerules.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import lab.Run;

@Mixin(Minecraft.class)
class Hook{
 @Inject(method="showWindow",at=@At("HEAD"),cancellable=true)
 private void hideLab(CallbackInfo ci){ci.cancel();}
 @Inject(method="renderFrame",at=@At(value="INVOKE",target="Lcom/mojang/renderpearl/api/device/GpuSurface;present()V",shift=At.Shift.AFTER))
 private void presentLab(boolean render,CallbackInfo ci){Run.count++;}
 @Inject(method="runTick",at=@At("RETURN"))
 private void endLab(boolean render,CallbackInfo ci){Run.tick(Minecraft.getInstance());}
}
