package lab;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.*;
import net.minecraft.world.level.gamerules.*;
import java.util.*;
import java.nio.file.*;
import java.nio.channels.*;
import java.io.*;

public class Run{
 static boolean start,init;
 static long until,last,stamp,prev;
 public static int count;
 static int first,frames,video;
 static String key,mode=System.getProperty("mode");
 static Path dir=Path.of("captures",mode);
 static LinkedList<String> jobs=new LinkedList<>();
 static StringBuilder buf;
 static float yaw,delta;
 static int length;
 static long heartbeat;
 public static void tick(Minecraft c){
 try{
 c.getFramerateLimitTracker().onInputReceived();long t=System.nanoTime();
 if(t>heartbeat){heartbeat=t+5_000_000_000L;System.out.println("LAB "+c.gui.screen()+" "+c.gui.overlay()+" "+count+" "+(c.player==null?"":c.player.position()+" "+c.player.getYRot()+" "+c.player.getXRot()));}
 if(!start && c.gui.screen() instanceof TitleScreen && c.gui.overlay()==null){
 start=true;Files.createDirectories(dir);
 if(Files.exists(Path.of("saves/Quay/level.dat")))c.createWorldOpenFlows().openWorld("Quay",()->{});
 else c.createWorldOpenFlows().createFreshLevel("Quay",new LevelSettings("Quay",GameType.SPECTATOR,LevelSettings.DifficultySettings.DEFAULT,true,WorldDataConfiguration.DEFAULT),new WorldOptions(781462L,false,false),p->p.lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),c.gui.screen());
 return;}
 if(c.player==null||c.level==null||c.gui.screen()!=null||c.gui.overlay()!=null||c.getSingleplayerServer()==null)return;
 if(!c.gui.hud.isHidden())c.gui.hud.toggle();
 var s=c.getSingleplayerServer();
 if(!init){init=true;s.execute(()->{var rules=s.overworld().getGameRules();for(var r:List.of(GameRules.ADVANCE_TIME,GameRules.ADVANCE_WEATHER,GameRules.SPAWN_MOBS))rules.set(r,false,s);});}
 if(buf!=null){frames++;buf.append(count).append(',').append(t-last).append('\n');last=t;}
 if(video>0){
 int index=length-video--;
 Path file=dir.resolve(key+String.format("%04d.rgba",index));
 Screenshot.takeScreenshot(c.gameRenderer.mainRenderTarget(),im->{try(im;var f=FileChannel.open(file,StandardOpenOption.CREATE,StandardOpenOption.TRUNCATE_EXISTING,StandardOpenOption.WRITE)){var b=im.getPixelBytes();while(b.hasRemaining())f.write(b);}catch(Exception e){throw new RuntimeException(e);}});
 float a=yaw+delta*(index+1)/length;
 c.player.setYRot(a);c.player.yRotO=a;
 return;}
 if(t<until)return;
 if(buf!=null){
 System.out.println("BENCH "+key+" "+stamp+" "+System.currentTimeMillis()+" "+frames+" "+(count-first)+" "+frames*1e9/(t-prev));
 Files.writeString(dir.resolve(key+".csv"),buf);buf=null;}
 if(jobs.isEmpty()){
 Path path=Path.of(mode+".txt");
 if(!Files.exists(path))return;
 jobs.addAll(Files.readAllLines(path));Files.delete(path);}
 while(!jobs.isEmpty()){
 String line=jobs.removeFirst().trim();if(line.isEmpty())continue;
 String[] a=line.split(" ");
 if(a[0].equals("quit")){c.stop();return;}
 if(a[0].equals("wait")){until=t+Long.parseLong(a[1])*1000000L;return;}
 if(a[0].equals("bench")){key=a[1];first=count;frames=0;prev=last=t;stamp=System.currentTimeMillis();buf=new StringBuilder("present,ns\n");until=t+Long.parseLong(a[2])*1000000L;return;}
 if(a[0].equals("film")){key=a[1];length=video=Integer.parseInt(a[2]);yaw=c.player.getYRot();delta=Float.parseFloat(a[3]);return;}
 if(a[0].equals("shot")){Path f=dir.resolve(a[1]+".png");Screenshot.takeScreenshot(c.gameRenderer.mainRenderTarget(),im->{try(im){im.writeToFile(f);System.out.println("SHOT "+f);}catch(Exception e){throw new RuntimeException(e);}});return;}
 s.execute(()->s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),line));
 }
 }catch(Exception e){e.printStackTrace();c.stop();}
 }
}
